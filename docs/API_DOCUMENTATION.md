# API documentation

The source API remains the authoritative backend contract. Start FastAPI and open `/docs` for interactive OpenAPI documentation. The React Axios client is in `frontend/src/api.js`; set `VITE_API_URL` to the backend `/api` base.

All original route handlers are preserved in `backend/app/main.py`. A full role-by-role endpoint contract and native React service mapping still needs to be completed before production acceptance. The React dashboard currently consumes `/auth/login`, `/auth/me`, `/dashboard/summary` and role navigation endpoints where supported. Unavailable endpoints are surfaced as empty/error states rather than fabricated records.
