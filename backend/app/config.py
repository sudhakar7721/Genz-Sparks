import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env.local")
load_dotenv(BASE_DIR / ".env")

DB_PATH=Path(os.getenv('EDUNEXA_DB_PATH',BASE_DIR/'data'/'edunexa.db'))
if not DB_PATH.is_absolute():
    DB_PATH=BASE_DIR/DB_PATH
UPLOAD_DIR=Path(os.getenv('EDUNEXA_UPLOAD_DIR',BASE_DIR/'uploads'))
if not UPLOAD_DIR.is_absolute():
    UPLOAD_DIR=BASE_DIR/UPLOAD_DIR
SECRET_KEY=os.getenv('EDUNEXA_SECRET_KEY','edunexa-development-secret-change-me')
CORS_ORIGINS=[x.strip() for x in os.getenv('EDUNEXA_CORS_ORIGINS','http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:3000,http://localhost:3000').split(',') if x.strip()]
DB_ENGINE=os.getenv('EDUNEXA_DB_ENGINE','mysql').strip().lower()
MYSQL_CONFIG={
    'host': os.getenv('MYSQL_HOST','127.0.0.1'),
    'port': int(os.getenv('MYSQL_PORT','3306')),
    'user': os.getenv('MYSQL_USER','root'),
    'password': os.getenv('MYSQL_PASSWORD',''),
    'database': os.getenv('MYSQL_DATABASE','edunexa'),
    'charset': 'utf8mb4',
    'use_unicode': True,
}
DB_PATH.parent.mkdir(parents=True,exist_ok=True); UPLOAD_DIR.mkdir(parents=True,exist_ok=True)
