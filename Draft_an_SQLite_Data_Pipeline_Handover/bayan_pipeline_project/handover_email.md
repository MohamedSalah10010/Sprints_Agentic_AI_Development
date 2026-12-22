# Handover Email

**To:** Leila Mansour  
**Subject:** Bayan Document AI – Metadata Pipeline Handover

Assalamu alaikum Leila,

I’m pleased to confirm that the document metadata pipeline has been implemented and is ready for your analytics workflow.

### Pipeline Overview

The pipeline processes the raw document metadata through the following steps:

1. **Data Extraction:** Reads `raw_documents.txt` using Python's built-in `open()` function in read mode.
2. **Data Parsing:** Splits each record using the pipe (`|`) delimiter and converts the extracted data into a list of dictionaries containing the document ID, language, status, and word count. Malformed records are skipped and counted.
3. **Database Setup:** Establishes a connection to `bayan_metadata.db` and creates the `documents` table if it does not already exist.
4. **Data Insertion:** Converts each dictionary into a tuple and inserts the records into SQLite using parameterized SQL statements. The transaction is committed after the insertion process.
5. **Data Export:** Retrieves records with an active status and exports them to `clean_export.csv`, including the column headers.

### Exception Handling and Database Safety

The main insertion and export operations are enclosed in a `try-except-finally` structure:

- **Try:** Executes database insertion, commits the changes, and retrieves active records.
- **Except:** Catches `sqlite3.Error` exceptions and logs descriptive error messages instead of allowing database errors to terminate the script unexpectedly.
- **Finally:** Closes the database cursor and connection to release resources, whether the database operations succeed or fail.

CSV file-writing errors are also handled separately using an `IOError` exception handler.

This structure helps prevent database resources from remaining open after an error. It significantly reduces the risk of database locks caused by unclosed connections, although it cannot guarantee that locking will never occur.

### Deliverables

The pipeline produces the following files:

- `bayan_metadata.db` — SQLite database containing the document metadata.
- `clean_export.csv` — CSV export containing the active document records, ready for analytics tools.

The notebook also includes a final verification step using Pandas to load the exported CSV and preview its contents.

The pipeline is now ready for review and integration into the analytics workflow.

Best regards,  
**Mohamed Salah**  
