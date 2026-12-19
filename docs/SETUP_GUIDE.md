# Setup guide

## 1. Requirements
- Windows 10/11
- Node.js 20+ and npm
- Python 3.10+
- MySQL 8+ server

## 2. Configure MySQL and migrate the existing data
From the `backend` directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create an empty MySQL database (for example `edunexa`), copy `.env.example` to `.env.local`, and set the MySQL connection values there. `.env.local` is ignored by Git; do not share or commit credentials.

From the repository root, run the migration once:

```powershell
python database/sqlite_to_mysql.py
```

The script copies the existing SQLite tables and data and verifies each table's row count. It refuses to modify a MySQL database that already contains tables. Keep `backend/data/edunexa.db` as a backup.

## 3. Start the FastAPI backend (MySQL runtime)
From the `backend` directory:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## 4. Start React frontend
Open another terminal in `frontend`:

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. `VITE_API_URL` defaults to `http://127.0.0.1:8000/api`.

## 5. Existing demo accounts
The original backend README lists these accounts (password `123456`):
- Student: `alexa@example.com`
- Faculty: `faculty@edunexa.com`
- HOD: `hod@edunexa.com`
- Management: `admin@edunexa.com`

Use only on a local development instance. Change passwords and the JWT secret before any deployment.

## 6. Build frontend
```powershell
cd frontend
npm run build
```

## 7. Preserved original interface
After starting Vite, open http://localhost:5173/legacy/index.html or choose **Original modules** from the new portal. This keeps the supplied legacy workflows accessible while native React migration remains incomplete.
