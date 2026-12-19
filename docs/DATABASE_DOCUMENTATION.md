# Database documentation

The supplied SQLite database is retained at `backend/data/edunexa.db`. It contains 28 application tables and the existing sample records. Table names and source row counts are listed in `FEATURE_INVENTORY.md`; the source schema is retained at `backend/app/schema.sql`.

`database/sqlite_to_mysql.py` is a one-time data copy utility. It transfers the tables and records and verifies counts. It does not change the FastAPI runtime driver. The backend currently imports `sqlite3`, uses positional `?` parameters and SQLite-specific SQL, so a MySQL runtime migration requires a dedicated connection/dialect refactor and endpoint regression tests before claiming MySQL support.
