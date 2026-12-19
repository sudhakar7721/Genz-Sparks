# Setup guide

## 1. Requirements
- Windows 10/11
- Node.js 20+ and npm
- Python 3.10+
- For optional data transfer: MySQL 8+ and `mysql-connector-python`

## 2. Start the existing FastAPI backend (SQLite runtime)
From the `backend` directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

The supplied backend currently uses SQLite. The included MySQL script transfers data, but the API runtime has not yet been switched to MySQL. Keep the SQLite DB backup until a separately tested runtime adapter is delivered.

## 3. Start React frontend
Open another terminal in `frontend`:

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. `VITE_API_URL` defaults to `http://127.0.0.1:8000/api`.

## 4. Existing demo accounts
The original backend README lists these accounts (password `123456`):
- Student: `alexa@example.com`
- Faculty: `faculty@edunexa.com`
- HOD: `hod@edunexa.com`
- Management: `admin@edunexa.com`

Use only on a local development instance. Change passwords and the JWT secret before any deployment.

## 5. SQLite-to-MySQL data transfer
Create the target MySQL database first, then set environment variables:

```powershell
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your-password"
$env:MYSQL_DATABASE="edunexa"
python -m pip install -r backend/requirements-mysql-migration.txt
python database/sqlite_to_mysql.py
```

The script creates tables, transfers rows, adds foreign-key constraints and compares row counts. It drops and recreates destination tables, so use an empty destination database and take a backup before running it. Review foreign-key delete/update behavior and indexes before production use.

## 6. Build frontend
```powershell
cd frontend
npm run build
```

## 7. Preserved original interface
After starting Vite, open http://localhost:5173/legacy/index.html or choose **Original modules** from the new portal. This keeps the supplied legacy workflows accessible while native React migration remains incomplete.
