# Pocket Pal Finance - Backend

Backend API for Pocket Pal Finance built with FastAPI, SQLAlchemy, and PostgreSQL.

## Tech Stack

- FastAPI
- SQLAlchemy
- PostgreSQL
- Uvicorn
- Pydantic

## Prerequisites

- Python 3.10+
- PostgreSQL
- Virtual environment (recommended)

## Environment Variables

Create a `.env` file in `Backend` with:

```env
DATABASE_URL=postgresql://<username>:<password>@<host>:<port>/<database>
SECRET_KEY=<your-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Setup

```bash
cd Backend
python -m venv env
# Windows PowerShell
.\env\Scripts\Activate.ps1
pip install -r requirements_clean.txt
```

If your environment is already set up, activate it and install dependencies:

```bash
cd Backend
.\env\Scripts\Activate.ps1
pip install -r requirements_clean.txt
```

## Run (Development)

```bash
uvicorn main:app --reload
```

API base URL: `http://127.0.0.1:8000`

## API Docs

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Notes

- On startup, `Base.metadata.create_all(...)` ensures missing tables are created.
- Lightweight startup migrations in `main.py` update the `settings` table for older databases.
- Keep backend running while using the frontend for full functionality.
