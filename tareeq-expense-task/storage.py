"""Everything that is saved, in SQLite (built into Python, nothing to install).

data/tareeq.db   the database (one file, created automatically)
data/receipts/   the receipt photos

Four tables:
    users        one row per account
    submissions  one row per chat message
    photos       one row per attached photo
    expenses     one row per payment found in a message

The ? marks in the SQL are placeholders. The values are passed separately, so
text typed by a user can never run as SQL.
"""
import hashlib
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"  # next to this file
DatabaseError = sqlite3.Error              # app.py catches this

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    username      TEXT PRIMARY KEY COLLATE NOCASE,  -- "Ali" and "ali" are the same
    salt          TEXT NOT NULL,
    password_hash TEXT NOT NULL,                    -- never the password itself
    role          TEXT NOT NULL                     -- technician / finance
);
CREATE TABLE IF NOT EXISTS submissions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    technician  TEXT NOT NULL,
    text        TEXT NOT NULL,
    sent_at     TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'new',   -- new / processed / failed
    reply       TEXT                           -- error message or note
);
CREATE TABLE IF NOT EXISTS photos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL REFERENCES submissions(id),
    number        INTEGER NOT NULL,            -- 1, 2, 3 within one message
    path          TEXT NOT NULL,               -- file name in data/receipts
    mime_type     TEXT NOT NULL,
    sha256        TEXT NOT NULL                -- fingerprint of the file content
);
CREATE TABLE IF NOT EXISTS expenses (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id       INTEGER NOT NULL REFERENCES submissions(id),
    status              TEXT NOT NULL,         -- saved / pending / dismissed
    amount_piasters     INTEGER,               -- money as whole piasters
    suggested_piasters  INTEGER,               -- value waiting to be confirmed
    question            TEXT,
    category            TEXT NOT NULL,
    description         TEXT NOT NULL,
    vendor              TEXT,
    expense_date        TEXT NOT NULL,
    photo_number        INTEGER,
    confirmed_by        TEXT                   -- message / technician
);
"""


@contextmanager
def _db():
    """Open the database for one operation: `with _db() as db:`.

    If the block finishes, all its changes are saved together. If it raises an
    error, none of them are. The connection is always closed.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATA_DIR / "tareeq.db")
    connection.row_factory = sqlite3.Row  # read columns by name: row["text"]
    try:
        connection.executescript(SCHEMA)  # creates the tables the first time
        with connection:                  # save on success, undo on error
            yield connection
    finally:
        connection.close()


def _piasters(amount):
    """120.50 EGP -> 12050. Whole numbers avoid rounding errors with money."""
    return None if amount is None else round(amount * 100)


def add_user(username: str, salt: str, password_hash: str, role: str) -> bool:
    """Save a new account. Returns False if the username already exists."""
    with _db() as db:
        # OR IGNORE: a duplicate username inserts nothing instead of failing.
        added = db.execute(
            "INSERT OR IGNORE INTO users (username, salt, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, salt, password_hash, role),
        ).rowcount
    return added == 1


def get_user(username: str):
    with _db() as db:
        return db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()


def add_submission(technician: str, text: str, photos: list[tuple[bytes, str]], sent_at: str) -> int:
    """Save the raw message BEFORE calling the AI, so a failure loses nothing."""
    folder = DATA_DIR / "receipts"
    folder.mkdir(parents=True, exist_ok=True)

    with _db() as db:
        submission_id = db.execute(
            "INSERT INTO submissions (technician, text, sent_at) VALUES (?, ?, ?)",
            (technician, text, sent_at),
        ).lastrowid  # the id the database just created

        for number, (data, mime_type) in enumerate(photos, start=1):
            # A random file name, so two photos never overwrite each other.
            filename = f"{uuid.uuid4().hex}.{mime_type.split('/')[-1]}"
            (folder / filename).write_bytes(data)
            db.execute(
                "INSERT INTO photos (submission_id, number, path, mime_type, sha256) VALUES (?, ?, ?, ?, ?)",
                (submission_id, number, filename, mime_type, hashlib.sha256(data).hexdigest()),
            )
    return submission_id


def get_submission(submission_id: int):
    with _db() as db:
        return db.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()


def submissions(technician: str | None = None):
    """All messages, or only one technician's."""
    with _db() as db:
        if technician is None:
            return db.execute("SELECT * FROM submissions ORDER BY id").fetchall()
        return db.execute(
            "SELECT * FROM submissions WHERE technician = ? ORDER BY id", (technician,)
        ).fetchall()


def photos_for(submission_id: int):
    """The photos of a message, with the full path of each file."""
    with _db() as db:
        rows = db.execute(
            "SELECT * FROM photos WHERE submission_id = ? ORDER BY number", (submission_id,)
        ).fetchall()
    return [{**dict(row), "path": DATA_DIR / "receipts" / row["path"]} for row in rows]


def sent_before(submission_id: int) -> bool:
    """Was the exact same photo file in an earlier, successfully processed message?"""
    with _db() as db:
        row = db.execute(
            """SELECT 1
               FROM photos AS mine
               JOIN photos AS other
                 ON other.sha256 = mine.sha256 AND other.submission_id < mine.submission_id
               JOIN submissions AS earlier
                 ON earlier.id = other.submission_id AND earlier.status = 'processed'
               WHERE mine.submission_id = ?""",
            (submission_id,),
        ).fetchone()
    return row is not None


def mark_failed(submission_id: int, message: str) -> None:
    """Remember why a message failed. Never overwrites a successful one."""
    with _db() as db:
        db.execute(
            "UPDATE submissions SET status = 'failed', reply = ? WHERE id = ? AND status != 'processed'",
            (message, submission_id),
        )


def save_result(submission_id: int, rows: list[dict], note: str | None) -> None:
    """Mark the message processed and save its expenses, all or nothing."""
    with _db() as db:
        # Only a message that is not yet processed can be taken. So pressing
        # Retry twice cannot save the same expenses twice.
        claimed = db.execute(
            "UPDATE submissions SET status = 'processed', reply = ? WHERE id = ? AND status != 'processed'",
            (note, submission_id),
        ).rowcount
        if not claimed:
            return

        for row in rows:
            db.execute(
                """INSERT INTO expenses
                   (submission_id, status, amount_piasters, suggested_piasters, question,
                    category, description, vendor, expense_date, photo_number, confirmed_by)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    submission_id, row["status"], _piasters(row["amount"]), _piasters(row["suggested"]),
                    row["question"], row["category"], row["description"], row["vendor"],
                    row["expense_date"], row["photo_number"],
                    "message" if row["status"] == "saved" else None,
                ),
            )


def expenses_for(submission_id: int):
    """The expenses found in one message."""
    with _db() as db:
        return db.execute(
            "SELECT * FROM expenses WHERE submission_id = ? ORDER BY id", (submission_id,)
        ).fetchall()


def all_expenses(status: str):
    """All expenses with this status, plus who sent them and what they wrote."""
    with _db() as db:
        return db.execute(
            """SELECT e.*, s.technician, s.text AS message, s.sent_at
               FROM expenses AS e
               JOIN submissions AS s ON s.id = e.submission_id
               WHERE e.status = ?
               ORDER BY e.expense_date, e.id""",
            (status,),
        ).fetchall()


def confirm(expense_id: int, amount: float, category: str) -> None:
    """The technician gave the amount: save the expense."""
    if not amount or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    with _db() as db:
        db.execute(
            """UPDATE expenses
               SET status = 'saved', amount_piasters = ?, category = ?, confirmed_by = 'technician'
               WHERE id = ? AND status = 'pending'""",
            (_piasters(amount), category, expense_id),
        )


def dismiss(expense_id: int) -> None:
    """Not an expense. The row is kept as history."""
    with _db() as db:
        db.execute("UPDATE expenses SET status = 'dismissed' WHERE id = ? AND status = 'pending'", (expense_id,))
