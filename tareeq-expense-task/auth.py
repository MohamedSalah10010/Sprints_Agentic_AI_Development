"""Register and log in. This file has no screens; app.py draws them.

Passwords are never stored. We store a "hash": a one-way scramble of the
password. To check a login we scramble what was typed and compare the results.
"""
import hashlib
import hmac
import os

import storage


def _hash(password: str, salt: bytes) -> str:
    """scrypt is deliberately slow, which makes guessing passwords expensive.

    The salt is random per user, so two equal passwords give different hashes.
    """
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def register(username: str, password: str, finance_code: str = "") -> str | None:
    """Create an account. Returns an error message, or None if it worked."""
    username = " ".join(username.split())  # tidy extra spaces
    if not username:
        return "Type a username."
    if len(password) < 8:
        return "The password needs at least 8 characters."

    # Everyone is a technician unless they know the finance code from .env.
    role = "technician"
    if finance_code:
        expected = os.getenv("FINANCE_CODE", "")
        # compare_digest takes the same time whether the guess is close or not.
        if not expected or not hmac.compare_digest(finance_code.encode(), expected.encode()):
            return "That finance code is wrong."
        role = "finance"

    salt = os.urandom(16)
    if not storage.add_user(username, salt.hex(), _hash(password, salt), role):
        return "That username is already taken."
    return None


def login(username: str, password: str) -> dict | None:
    """Return {"username", "role"} if the password is right, otherwise None."""
    user = storage.get_user(" ".join(username.split()))
    if user is None:
        return None
    attempt = _hash(password, bytes.fromhex(user["salt"]))
    if not hmac.compare_digest(attempt, user["password_hash"]):
        return None
    return {"username": user["username"], "role": user["role"]}
