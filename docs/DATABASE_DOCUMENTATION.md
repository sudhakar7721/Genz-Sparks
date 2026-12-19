# Database documentation

The FastAPI application uses MySQL at runtime. Connection settings are read from `backend/.env`; see `backend/.env.example`. The supplied SQLite database at `backend/data/edunexa.db` is retained as the source and backup for migrating existing records.

`database/sqlite_to_mysql.py` performs the one-time transfer. Create the target MySQL database first; the script refuses to run if it contains tables, copies all SQLite tables and rows, adds indexes and foreign keys, and verifies row counts. It does not drop or replace existing target tables. Install backend requirements before running it.

After migration, the backend seeds the existing 77 accounts and application defaults during startup while preserving stored password hashes. Do not run the migration again against a populated database.
