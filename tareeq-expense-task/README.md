# Tareeq Expense Chat

Technicians send a message (Arabic, English or mixed) or a receipt photo. Gemini
extracts the expenses, and finance sees them on a second page with CSV export.

## Run

Needs Python 3.10+ and a Gemini API key.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
Copy-Item .env.example .env       # then put your GEMINI_API_KEY in .env
streamlit run app.py
```

No database server is needed. Data is saved in the `data/` folder.

Tests (no key or internet needed): `pytest -q`

## Accounts

Open the app and use the **Register** tab, then **Log in**.

- Technicians leave the finance code empty. They see only their own messages.
- Finance sets `FINANCE_CODE` in `.env`, restarts the app, and types it when
  registering. Only finance accounts see the **Saved expenses** page.

Refreshing the browser logs you out.

## How one message flows

1. `app.py` saves the raw text and photos first, so nothing is lost if the AI fails.
2. `extractor.py` sends them to Gemini and asks for JSON in a fixed (Pydantic) shape.
3. `rules.py` checks the answer. An amount is saved automatically only if the
   technician typed that number.
4. `storage.py` writes the result to SQLite.

## When the app asks instead of saving

- The amount is missing, approximate, or a range.
- The amount had to be calculated, such as "2 meals at 50".
- It came from a photo (code cannot verify what is printed).
- The currency is not EGP.
- The same photo file was sent before.

## What is saved for each expense

Technician, date, amount (in piasters), category, description, vendor, photo,
the original message, send time, and who confirmed the amount.

## Failures

Gemini calls are retried automatically (up to 3 attempts, 45 seconds each). If a
message still fails, the chat says nothing was recorded and shows **Retry**. The
finance page lists these messages so none are forgotten.

## Limits

- Anyone who can open the app can register as a technician.
- No password reset and no limit on login attempts.
- Saved expenses cannot be edited or deleted.
- Only an identical photo file is detected as a duplicate.
- Messages and photos are sent to Google Gemini.
