"""The screens of the app (Streamlit). Run it with:  streamlit run app.py

There are five files, each with one job:
    auth.py       registers users and checks passwords
    app.py        what the user sees, and the order in which things happen
    extractor.py  asks Gemini to turn a message or photo into structured data
    rules.py      decides: save the amount, or ask the technician
    storage.py    reads and writes the database

How Streamlit works: it runs this whole file again, top to bottom, on every click
or message. So nothing is remembered in normal variables. Anything that must
survive is kept in the database or in st.session_state.
"""
import csv
import io
import logging
import os
from datetime import datetime
from time import perf_counter  # a stopwatch, used to log how long a message takes
from typing import get_args
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

# Read the .env file first, because the modules imported below use its values.
load_dotenv()

import streamlit as st

import auth
import extractor
import rules
import storage

# Print INFO messages (timings, token counts) in the terminal, not only warnings.
logging.basicConfig(level=logging.INFO)

# --- Optional tracing with Langfuse ------------------------------------------
# This only runs if both Langfuse keys are in .env. The app works without it.
if os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"):
    from langfuse import get_client
    from openinference.instrumentation.google_genai import GoogleGenAIInstrumentor

    get_client()  # starts the Langfuse connection
    instrumentor = GoogleGenAIInstrumentor()  # records every Gemini call
    # Streamlit re-runs this file often. Without this check the library is set up
    # again each time and warns "Attempting to instrument while already instrumented".
    if not instrumentor.is_instrumented_by_opentelemetry:
        instrumentor.instrument()

# --- Constants ----------------------------------------------------------------
CAIRO = ZoneInfo("Africa/Cairo")  # "today" means today in Egypt
CATEGORIES = list(get_args(extractor.Category))  # the choices listed in extractor.py
# File extension -> the content type we must tell Gemini. Also the allowed uploads.
MIME = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}


# --- Processing one message ---------------------------------------------------
def process(submission_id: int) -> None:
    """Ask the model, apply the rules, save. Used for new messages and for Retry.

    The message is already in the database when this runs, so a failure here
    never loses what the technician sent.
    """
    started_at = perf_counter()  # start the stopwatch
    try:
        # 1. Load the message and its photos back from the database.
        submission = storage.get_submission(submission_id)
        photos = storage.photos_for(submission_id)
        # Use the day it was SENT, so a Retry tomorrow does not change the date.
        sent_day = datetime.fromisoformat(submission["sent_at"]).date()

        # 2. Ask Gemini what was spent.
        images = [(p["path"].read_bytes(), p["mime_type"]) for p in photos]
        result = extractor.extract(submission["text"], images, sent_day)

        # 3. Check the answer with our own rules (never trust the model alone).
        rows = rules.review(result, submission["text"], len(photos), sent_day)

        # 4. The exact same photo was sent earlier: ask, to avoid paying twice.
        if rows and storage.sent_before(submission_id):
            for row in rows:
                row.update(
                    status="pending",
                    suggested=row["amount"] or row["suggested"],
                    amount=None,
                    question="This photo was sent before. Save it only if it is a different payment.",
                )

        # 5. If nothing was found, say so. Silence is not allowed.
        note = result.note
        if not rows and not note:
            note = "I found no expense in this message. Please write what you paid and how much."

        # 6. Save everything in one go.
        storage.save_result(submission_id, rows, note)
        logging.info("message %s processed in %.1f s", submission_id, perf_counter() - started_at)

    except extractor.ExtractionError as error:
        # An expected problem (AI busy, no internet...). The text is safe to show.
        logging.warning("message %s failed: %s", submission_id, error)
        storage.mark_failed(submission_id, str(error))
    except Exception:
        # Anything else is a bug. Log the full traceback for us, and still tell the user.
        logging.exception("message %s failed", submission_id)
        storage.mark_failed(submission_id, "Something went wrong in the app and nothing was recorded. Press Retry.")


def handle_new_message(technician: str, text: str, files) -> None:
    """Decide what a new chat message is: an answer to a question, or a new expense."""
    text = text.strip()
    # Each photo becomes (file content, content type).
    photos = [(f.getvalue(), MIME[f.name.rsplit(".", 1)[-1].lower()]) for f in files]
    if not text and not photos:
        return

    # A message that is only a number (like "150") can answer an open question.
    amount = None if photos else rules.parse_amount(text)
    if amount:
        waiting = [e for e in storage.all_expenses("pending") if e["technician"] == technician]
        if len(waiting) == 1:  # only one question is open, so we know what it answers
            storage.confirm(waiting[0]["id"], amount, waiting[0]["category"])
            st.toast(f"Saved {amount:,.2f} EGP.")
            return
        if len(waiting) > 1:  # several are open: do not guess which one
            st.session_state.warning = (
                f"{len(waiting)} expenses are waiting, so I don't know which one {amount:g} is for. "
                "Type it in the box under the right one."
            )
            return

    # A new expense: save the raw message FIRST, then ask the model.
    submission_id = storage.add_submission(technician, text, photos, datetime.now(CAIRO).isoformat())
    with st.spinner("Reading your expense…"):
        process(submission_id)


# --- Chat page ------------------------------------------------------------------
def show_pending(expense) -> None:
    """A small form asking the technician to type or confirm an amount."""
    # st.form waits for a button press before re-running the app.
    # The key must be unique, so it includes the expense id.
    with st.form(f"pending-{expense['id']}"):
        photo = f" · photo {expense['photo_number']}" if expense["photo_number"] else ""
        st.warning(f"**Not saved yet** · {expense['description']}{photo}\n\n{expense['question']}")

        # Pre-fill the box only if there is a suggested value to confirm.
        suggested = expense["suggested_piasters"]  # money is stored in piasters
        amount = st.number_input(
            "Amount (EGP)", min_value=0.01, step=1.0, format="%.2f",
            value=suggested / 100 if suggested else None,
        )
        category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(expense["category"]))

        left, right = st.columns(2)
        save = left.form_submit_button("Save amount", type="primary")
        skip = right.form_submit_button("Not an expense")

    if save:
        if amount is None:
            st.error("Type the amount first.")
            return
        storage.confirm(expense["id"], amount, category)
        st.rerun()  # redraw the page so the form disappears
    if skip:
        storage.dismiss(expense["id"])
        st.rerun()


def show_submission(submission) -> None:
    """Draw one message and the app's reply to it."""
    with st.chat_message("user"):
        if submission["text"]:
            st.text(submission["text"])  # st.text shows it exactly as typed
        for photo in storage.photos_for(submission["id"]):
            if photo["path"].exists():
                st.image(str(photo["path"]), width=220)

    with st.chat_message("assistant"):
        # "failed", or "new" (the app stopped in the middle): say so and offer Retry.
        if submission["status"] != "processed":
            st.error(
                f"**Nothing was recorded from this message.** "
                f"{submission['reply'] or 'It was interrupted before it finished.'}\n\n"
                "Your message and photos are kept."
            )
            if st.button("Retry", key=f"retry-{submission['id']}"):
                with st.spinner("Trying again…"):
                    process(submission["id"])
                st.rerun()
            return

        # Processed: show what happened to each expense found in the message.
        for expense in storage.expenses_for(submission["id"]):
            if expense["status"] == "saved":
                st.success(
                    f"Saved **{expense['amount_piasters'] / 100:,.2f} EGP** · "
                    f"{expense['category']} · {expense['description']} · {expense['expense_date']}"
                )
            elif expense["status"] == "pending":
                show_pending(expense)
            else:  # dismissed
                st.caption(f"Dismissed: {expense['description']}")
        if submission["reply"]:  # a note from the model
            st.info(submission["reply"])


def chat_page() -> None:
    st.title("Send an expense")
    # The name comes from the login, so nobody can send expenses as someone else.
    technician = st.session_state.user["username"]

    # The chat box. It returns None until the user presses send.
    message = st.chat_input(
        "e.g. دفعت 120 بنزين, or attach a receipt",
        accept_file="multiple", file_type=list(MIME), max_upload_size=10,  # MB per file
    )
    if message:
        handle_new_message(technician, message.text, message.files)
    # Show a warning left by handle_new_message, once (pop removes it).
    if warning := st.session_state.pop("warning", None):
        st.warning(warning)

    for submission in storage.submissions(technician):  # the chat history
        show_submission(submission)


# --- Finance page -----------------------------------------------------------------
def to_csv(rows: list[dict]) -> bytes:
    """Turn the table into a CSV file that opens in Excel."""
    def safe(value):
        # Text starting with = + - @ could run as a formula in Excel. The ' stops that.
        return "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value

    out = io.StringIO()  # a file kept in memory
    writer = csv.DictWriter(out, fieldnames=list(rows[0]))  # column names
    writer.writeheader()
    writer.writerows({k: safe(v) for k, v in row.items()} for row in rows)
    return out.getvalue().encode("utf-8-sig")  # "-sig" makes Excel show Arabic correctly


def records_page() -> None:
    st.title("Saved expenses")

    # Warn about anything that is NOT counted in the totals, so nothing gets missed.
    unread = [s for s in storage.submissions() if s["status"] != "processed"]
    waiting = storage.all_expenses("pending")
    if unread or waiting:
        st.warning(
            f"Not in the totals: {len(waiting)} expense(s) waiting for the technician, "
            f"{len(unread)} message(s) that could not be read."
        )

    # Filters. A date looks like 2027-01-31, so its first 7 characters are the month.
    saved = storage.all_expenses("saved")
    months = sorted({e["expense_date"][:7] for e in saved}, reverse=True)
    names = sorted({e["technician"] for e in saved})
    left, right = st.columns(2)
    month = left.selectbox("Month", ["All"] + months)
    name = right.selectbox("Technician", ["All"] + names)
    shown = [
        e for e in saved
        if month in ("All", e["expense_date"][:7]) and name in ("All", e["technician"])
    ]

    if shown:
        table = [{
            "id": e["id"], "date": e["expense_date"], "technician": e["technician"],
            "amount_egp": e["amount_piasters"] / 100, "category": e["category"],
            "description": e["description"], "vendor": e["vendor"],
            "amount_from": "typed in message" if e["confirmed_by"] == "message" else "confirmed by technician",
            "original_message": e["message"], "sent_at": e["sent_at"],
        } for e in shown]
        st.metric("Total", f"{sum(e['amount_piasters'] for e in shown) / 100:,.2f} EGP")
        st.dataframe(table, hide_index=True)
        st.download_button("Download CSV", to_csv(table), "expenses.csv", "text/csv")

        # Lets finance look at the receipt behind any saved line.
        with st.expander("Check a receipt"):
            chosen = st.selectbox("Expense id", [e["id"] for e in shown])
            expense = next(e for e in shown if e["id"] == chosen)
            photos = [
                p for p in storage.photos_for(expense["submission_id"])
                if expense["photo_number"] in (None, p["number"]) and p["path"].exists()
            ]
            for photo in photos:
                st.image(str(photo["path"]), width=350)
            if not photos:
                st.caption("No photo for this expense.")
    else:
        st.info("No saved expenses yet.")

    if waiting:
        st.subheader("Waiting for the technician")
        st.dataframe([{"technician": e["technician"], "description": e["description"],
                       "question": e["question"], "sent_at": e["sent_at"]} for e in waiting], hide_index=True)
    if unread:
        st.subheader("Messages that could not be read")
        st.dataframe([{"technician": s["technician"], "message": s["text"], "problem": s["reply"],
                       "sent_at": s["sent_at"]} for s in unread], hide_index=True)


# --- Login and register ---------------------------------------------------------
def login_page() -> None:
    st.title("Tareeq Expenses")
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab, st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")  # shows dots
        if st.form_submit_button("Log in", type="primary"):
            user = auth.login(username, password)
            if user:
                # session_state remembers the user while this browser tab is open.
                st.session_state.user = user
                st.rerun()
            # Do not say which part was wrong, so usernames cannot be probed.
            st.error("Wrong username or password.")

    with register_tab, st.form("register"):
        username = st.text_input("Username", help="Use your full name. It is how you get paid back.")
        password = st.text_input("Password (8 characters or more)", type="password")
        repeat = st.text_input("Repeat password", type="password")
        code = st.text_input("Finance code (finance team only, otherwise leave empty)", type="password")
        if st.form_submit_button("Create account"):
            error = "The two passwords do not match." if password != repeat else auth.register(username, password, code)
            if error:
                st.error(error)
            else:
                st.success("Account created. Open the Log in tab.")


# --- App start ------------------------------------------------------------------
st.set_page_config(page_title="Tareeq Expenses", page_icon="🧾")

# Which pages exist depends on who is logged in. A page that is not in this list
# cannot be opened, even by typing its address.
user = st.session_state.get("user")
if user is None:
    pages = [st.Page(login_page, title="Log in")]
else:
    pages = [st.Page(chat_page, title="Send an expense", default=True)]
    if user["role"] == "finance":  # only finance sees everybody's expenses
        pages.append(st.Page(records_page, title="Saved expenses", url_path="records"))

    st.sidebar.write(f"Logged in as **{user['username']}** ({user['role']})")
    if st.sidebar.button("Log out"):
        st.session_state.clear()  # forget everything about this user
        st.rerun()

try:
    st.navigation(pages).run()
except (OSError, storage.DatabaseError):
    # The disk or database failed. Never fail silently.
    logging.exception("Storage failure")
    st.error("**The app could not read or save data. Your last action may not be saved.** "
             "Please tell the AI team and keep your receipt.")
