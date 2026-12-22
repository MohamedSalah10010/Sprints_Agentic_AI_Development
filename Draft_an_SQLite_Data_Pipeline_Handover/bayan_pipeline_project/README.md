# Bayan Document AI – Metadata Pipeline

A Python-based data pipeline that parses raw document metadata, stores valid records in an SQLite database, and exports active documents to CSV.

## Project Structure

```text
bayan_pipeline_project/
├── raw_documents.txt       # Raw document metadata
├── pipeline_code.ipynb     # Main pipeline notebook
├── bayan_metadata.db       # SQLite database
├── clean_export.csv        # Exported active records
├── handover_email.md       # Project handover email
└── README.md               # Project documentation
```

## Technologies Used

- **Python** – Data processing and pipeline logic.
- **SQLite3** – Database connection, table creation, and data storage.
- **CSV** – Exporting processed records.
- **Logging** – Recording parsing and database errors.
- **Pandas** – Previewing the exported CSV.

## Pipeline Workflow

1. **Read:** Load `raw_documents.txt`.
2. **Parse:** Split records using the pipe (`|`) delimiter and convert them into a list of dictionaries.
3. **Validate:** Skip malformed records and track skipped lines.
4. **Store:** Create the SQLite `documents` table and insert valid records using parameterized SQL queries.
5. **Export:** Retrieve active records and save them to `clean_export.csv`.
6. **Verify:** Load the CSV with Pandas and preview the results.

## Database Schema

The `documents` table contains:

| Column | Data Type | Description |
|---|---|---|
| `id` | INTEGER | Document ID (Primary Key) |
| `language` | TEXT | Document language |
| `status` | TEXT | Processing status |
| `word_count` | INTEGER | Number of words |

Original IDs such as `DOC001` are converted to integers such as `1` to match the database schema.

## Error Handling

The pipeline uses Python exception handling to improve reliability:

- `FileNotFoundError` handles missing input files.
- `ValueError` handles invalid numeric values.
- `sqlite3.Error` handles database-related errors.
- `IOError` handles CSV export errors.
- `finally` closes the database cursor and connection to release resources.

## How to Run

1. Ensure Python 3 is installed.
2. Open a terminal in the project directory.
3. Launch Jupyter Notebook:

   ```bash
   jupyter notebook
   ```

4. Open and run `pipeline_code.ipynb` from top to bottom.

For the final Pandas verification step, install Pandas if necessary:

```bash
pip install pandas
```

The other pipeline components use Python standard libraries.

## Output

- `bayan_metadata.db` – Stores the parsed document metadata.
- `clean_export.csv` – Contains records whose status is `Active`.

The supplied dataset includes malformed records, which the parser skips rather than inserting into the database.

---

**Project:** Bayan Document AI – Metadata Pipeline Scaffold  
**Author:** Mohamed Salah