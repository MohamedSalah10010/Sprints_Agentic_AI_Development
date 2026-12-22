# OmniCore User ID Processing

A small Python refactoring exercise for the OmniCore ML data-ingestion pipeline. The project demonstrates how to extract repeated ID-processing logic into a reusable function, classify numeric IDs as even or odd, and handle invalid input without stopping the entire batch.

## What it demonstrates

- **Function extraction:** `process_id(user_id)` keeps conversion, validation, and ID classification in one reusable place.
- **Error handling:** a `try/except ValueError` block catches values that cannot be converted to integers.
- **Even/odd classification:** the modulus operator (`% 2`) identifies whether an integer is even or odd.
- **Loop control:** `continue` skips invalid records, while `break` stops processing when the `STOP` sentinel is encountered.
- **Readable output:** status messages make it easier to follow the batch-processing flow.

## Project files

| File | Description |
|---|---|
| `process_users.py` | Refactored user-ID processing script. |
| `legacy_script-py.py` | Original script, included for comparison. |
| `user_ids-csv.csv` | CSV input data used by the current refactored script. |
| `console_output.txt` | Captured example terminal output. |
| `mail.md` | Brief email reply to Aisha. |

## Requirements

- Python 3
- Pandas (`process_users.py` currently imports `pandas`)

Install the dependency:

```bash
python3 -m pip install pandas
```

## Run

Run the script from the directory that contains the `project/` folder:

```bash
python3 project/process_users.py
```

The script currently reads the `user_ids-csv.csv` file using a relative path, so run it from the directory containing `project/`.

## Processing flow

1. Read the user IDs from the CSV input.
2. Pass each ID to `process_id()`.
3. Convert the value to an integer and classify it as even or odd.
4. If conversion raises `ValueError`, report the invalid value and skip it.
5. Stop the loop when the `STOP` value is encountered.

## Review notes

The current source files still need a few corrections before this repository can be considered a fully verified match for the task specification:

- The parity test in `process_users.py` is inverted. The current expression stores `id_as_number % 2` and then treats a truthy result as even. Use `id_as_number % 2 == 0` for the even branch.
- The task asks for a `user_list` containing `[102, 105, 'N/A', 108, 'STOP', 110]`; the current script instead loads IDs from the CSV.
- The supplied `console_output.txt` does not correspond to the values in the supplied CSV, so regenerate it after correcting and running the script.
- The task asks for the exact message `Invalid ID format`; align the exception message's capitalization if strict matching is required.

Once those points are addressed and the output is regenerated, the repository will provide a consistent demonstration of the requested refactoring.

## Learning outcome

Moving the processing logic into a function reduces duplication, gives the operation a clear input and return value, and makes validation and classification easier to test and maintain. The loop becomes simpler because it delegates record-level work to `process_id()` and handles only the overall batch flow.
