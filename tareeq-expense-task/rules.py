"""The "never guess" rules.

They are plain Python, so they hold even when the model gets something wrong.
An amount is saved automatically only if the technician typed that number.
In every other case the technician is asked.
"""
import re
from collections import Counter  # counts how many times each value appears
from datetime import date

# Translation table: Arabic and Persian digits (and their separators) -> English ones.
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")


def numbers_in(text: str) -> Counter:
    """Every number written in the text, e.g. 'دفعت ١٢٠ بنزين' -> {120.0: 1}."""
    text = text.translate(_DIGITS)
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)  # remove thousands commas: 1,250 -> 1250
    return Counter(float(n) for n in re.findall(r"\d+(?:\.\d+)?", text))


def parse_amount(text: str) -> float | None:
    """Return the number only if the WHOLE message is an amount, like '150' or '١٥٠ جنيه'."""
    cleaned = text.translate(_DIGITS).strip()
    match = re.fullmatch(r"(\d+(?:\.\d{1,2})?)\s*(?:egp|le|جنيه|ج)?", cleaned, re.IGNORECASE)
    if not match or float(match.group(1)) <= 0:
        return None
    return float(match.group(1))


def _safe_date(value: str | None, today: date) -> str:
    """Use the model's date if it is valid. Never allow a date in the future."""
    try:
        parsed = date.fromisoformat(value or "")
    except ValueError:  # missing or badly written
        return today.isoformat()
    return min(parsed, today).isoformat()


def review(extraction, text: str, photo_count: int, today: date) -> list[dict]:
    """Decide for each expense: save it, or ask.

    status "saved"   : the amount is typed in the message itself.
    status "pending" : ask. "suggested" is a value to confirm, or None to type it.
    """
    available = numbers_in(text)          # numbers the technician really typed
    rows, photos_covered = [], set()

    for item in extraction.expenses:
        # Ignore zero, negative, or uncertain amounts.
        amount = item.amount if item.amount and item.amount > 0 else None
        if not item.amount_is_certain:
            amount = None

        question = None  # stays None only if it is safe to save
        if amount is None:
            question = item.question or "How much did you pay?"
        elif item.currency.upper() != "EGP":
            question = f"This looks like {amount:g} {item.currency}. How much was it in EGP?"
            amount = None  # do not suggest a foreign number as pounds
        elif photo_count:
            # Code cannot check what is printed in a photo, so a person does.
            question = f"I read {amount:,.2f} EGP. Is that right?"
        elif available[amount] > 0:
            available[amount] -= 1  # each typed number can justify only one expense
        else:
            question = f"I understood {amount:,.2f} EGP, but you did not type that number. Is it right?"

        # Which photo did this come from? Ignore numbers that do not exist.
        photo = item.photo_number if item.photo_number in range(1, photo_count + 1) else None
        if photo_count == 1:
            photo = 1
        photos_covered.add(photo)

        rows.append({
            "status": "pending" if question else "saved",
            "amount": None if question else amount,
            "suggested": amount if question else None,
            "question": question,
            "category": item.category,
            "description": item.description,
            "vendor": item.vendor,
            "expense_date": _safe_date(item.expense_date, today),
            "photo_number": photo,
        })

    # A photo must never disappear without a word: ask about any the model skipped.
    for number in range(1, photo_count + 1):
        if number not in photos_covered:
            rows.append({
                "status": "pending", "amount": None, "suggested": None,
                "question": f"I found no expense in photo {number}. Type the amount, or dismiss it.",
                "category": "other", "description": f"Unread photo {number}", "vendor": None,
                "expense_date": today.isoformat(), "photo_number": number,
            })
    return rows
