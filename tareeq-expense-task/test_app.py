"""Automatic tests. Run with:  pytest -q

They use a fake Gemini and a temporary database, so they need no API key and no
internet, and they never touch your real data.
"""
from datetime import date
from types import SimpleNamespace

import pytest
from google.genai import errors
from streamlit.testing.v1 import AppTest

import auth
import extractor
import rules
import storage

TODAY = date(2027, 1, 1)
PNG = b"\\x89PNG fake"


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Give each test its own empty database in a temporary folder."""
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)


def item(amount=120, certain=True, **changes):
    """Build a valid typed model response without calling Gemini."""
    values = dict(
        amount=amount, amount_is_certain=certain, currency="EGP",
        category="fuel", description="Fuel", vendor=None,
        expense_date=None, photo_number=None, question=None,
    )
    return extractor.ExtractedExpense(**{**values, **changes})


def result(*items, note=None):
    """Wrap extracted expenses in the same Pydantic response schema Gemini returns."""
    return extractor.Extraction(expenses=list(items), note=note)


# --- Deterministic business rules ----------------------------------------------
@pytest.mark.parametrize("text", ["دفعت 120 بنزين", "دفعت ١٢٠ بنزين", "120 fuel"])
def test_typed_amount_is_saved(text):
    assert rules.review(result(item()), text, 0, TODAY)[0]["status"] == "saved"


@pytest.mark.parametrize("extraction,text", [
    (result(item(None, False)), "دفعت بنزين"),
    (result(item(120, False)), "حوالي 120"),
    (result(item(100)), "2 meals at 50"),  # calculated amount was never written
    (result(item(120, currency="USD")), "120 dollars"),
    (result(item(-5)), "-5"),
])
def test_doubtful_amount_is_asked(extraction, text):
    row = rules.review(extraction, text, 0, TODAY)[0]
    assert row["status"] == "pending" and row["amount"] is None


def test_one_written_number_cannot_justify_two_expenses():
    rows = rules.review(result(item(50), item(50)), "50 parking", 0, TODAY)
    assert [r["status"] for r in rows] == ["saved", "pending"]


def test_photo_amounts_are_confirmed_and_no_photo_is_dropped():
    rows = rules.review(result(item(photo_number=1)), "", 2, TODAY)
    assert [(r["status"], r["suggested"], r["photo_number"]) for r in rows] == [
        ("pending", 120, 1), ("pending", None, 2)
    ]


# --- Gemini API behavior (fake client; no API key or network) -------------------
class FakeClient:
    """Minimal stand-in for the Gemini client's models.generate_content API."""

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), 0
        self.models = self

    def generate_content(self, **_):
        self.calls += 1
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(text=reply)


def test_bad_reply_is_retried_once():
    client = FakeClient("not json", result(item()).model_dump_json())
    assert extractor.extract("120", [], TODAY, client).expenses[0].amount == 120
    assert client.calls == 2


@pytest.mark.parametrize("reply", [None, errors.APIError(429, {}), errors.APIError(503, {}), TimeoutError()])
def test_failures_become_clear_errors(reply):
    with pytest.raises(extractor.ExtractionError):
        extractor.extract("120", [], TODAY, FakeClient(reply, reply))


def test_code_bug_is_not_reported_as_internet_problem():
    with pytest.raises(NameError):
        extractor.extract("120", [], TODAY, FakeClient(NameError("logging")))


def test_wrong_key_is_not_blamed_on_the_photo():
    error = errors.APIError(400, {"error": {"message": "API key not valid."}})
    with pytest.raises(extractor.ExtractionError, match="API key"):
        extractor.extract("120", [], TODAY, FakeClient(error))


# --- Storage tests ---------------------------------------------------
def test_photo_is_stored_and_resend_is_detected(test_database):
    first = storage.add_submission("Ali", "", [(PNG, "image/png")], "2027-01-01T10:00:00+02:00")
    storage.save_result(first, [], None)
    second = storage.add_submission("Ali", "", [(PNG, "image/png")], "2027-01-01T11:00:00+02:00")

    assert storage.photos_for(second)[0]["path"].read_bytes() == PNG
    assert storage.sent_before(second)


def test_processing_twice_does_not_duplicate(test_database):
    submission = storage.add_submission("Ali", "120", [], "2027-01-01T10:00:00+02:00")
    rows = rules.review(result(item()), "120", 0, TODAY)
    storage.save_result(submission, rows, None)
    storage.save_result(submission, rows, None)
    assert len(storage.all_expenses("saved")) == 1


# --- Streamlit integration tests ------------------------------------------------
def open_app(monkeypatch, reply):
    """Replace Gemini with a deterministic fake, then launch the real Streamlit app."""
    def fake(*args, **kwargs):
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(extractor, "extract", fake)
    app = AppTest.from_file("app.py")
    app.session_state["user"] = {"username": "Ali", "role": "technician"}  # logged in
    return app.run()


def test_chat_saves_an_expense(monkeypatch, test_database):
    app = open_app(monkeypatch, result(item()))
    app.chat_input[0].set_value("دفعت 120 بنزين").run()
    assert not app.exception
    assert "120.00 EGP" in app.success[0].value


def test_successful_message_logs_no_error(monkeypatch, test_database, caplog):
    app = open_app(monkeypatch, result(item()))
    app.chat_input[0].set_value("120 fuel").run()
    assert not [r for r in caplog.records if r.levelname == "ERROR"]


def test_missing_amount_is_asked_then_answered_in_chat(monkeypatch, test_database):
    app = open_app(monkeypatch, result(item(None, False, question="كام؟")))
    app.chat_input[0].set_value("دفعت بنزين").run()
    assert not app.exception and storage.all_expenses("saved") == []
    app.chat_input[0].set_value("١٥٠").run()
    assert storage.all_expenses("saved")[0]["amount_piasters"] == 15000


def test_suggested_amount_can_be_confirmed(monkeypatch, test_database):
    app = open_app(monkeypatch, result(item(100)))
    app.chat_input[0].set_value("2 meals at 50").run()
    next(b for b in app.button if b.label == "Save amount").click().run()
    assert not app.exception
    assert storage.all_expenses("saved")[0]["confirmed_by"] == "technician"


def test_failure_is_shown_kept_and_retried(monkeypatch, test_database):
    app = open_app(monkeypatch, extractor.ExtractionError("Service is busy."))
    app.chat_input[0].set_value("120 fuel").run()
    assert "Nothing was recorded" in app.error[0].value
    assert storage.submissions("Ali")[0]["text"] == "120 fuel"

    monkeypatch.setattr(extractor, "extract", lambda *a, **k: result(item()))
    next(b for b in app.button if b.label == "Retry").click().run()
    assert not app.exception and len(storage.all_expenses("saved")) == 1


# --- Login and register ---------------------------------------------------------
def test_register_and_login(test_database, monkeypatch):
    monkeypatch.setenv("FINANCE_CODE", "secret-code")
    assert auth.register("Ali", "password123") is None
    assert auth.register("ali", "password123")             # name already taken
    assert auth.register("Sara", "short")                  # password too short
    assert auth.register("Hala", "password123", "wrong")   # bad finance code
    assert auth.register("Hala", "password123", "secret-code") is None

    assert auth.login("ali", "password123") == {"username": "Ali", "role": "technician"}
    assert auth.login("Hala", "password123")["role"] == "finance"
    assert auth.login("Ali", "wrong-password") is None
    assert storage.get_user("Ali")["password_hash"] != "password123"


def test_logged_out_visitor_cannot_send_expenses(test_database):
    app = AppTest.from_file("app.py").run()
    assert not app.exception and len(app.chat_input) == 0


def test_login_form_opens_the_chat(test_database):
    auth.register("Ali", "password123")
    app = AppTest.from_file("app.py").run()
    app.text_input[0].set_value("Ali")
    app.text_input[1].set_value("password123")
    next(b for b in app.button if b.label == "Log in").click().run()
    assert not app.exception and len(app.chat_input) == 1
