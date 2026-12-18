# EDUNEXA – Smart Education Portal

This delivery combines a premium React + Vite animated portal shell with the original EduNexa application preserved for compatibility. The FastAPI backend now uses MySQL; the supplied SQLite database remains the source for one-time data migration.

## Start quickly
1. Start backend: see `docs/SETUP_GUIDE.md`.
2. Start frontend: `cd frontend`, `npm install`, `npm run dev`.
3. Open `http://localhost:5173`.

## Important migration status
This is a staged modernization, not a completed full rewrite of every original workflow. The original HTML/JS frontend is preserved under `frontend/public/legacy` and linked from the new shell. See `docs/FEATURE_INVENTORY.md` for verified inventory and outstanding work.

Never use the demo credentials or default JWT secret in production.
