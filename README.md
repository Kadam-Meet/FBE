# Pocket Pal Finance - Backend

Backend service for Pocket Pal Finance, built with FastAPI, SQLAlchemy, and PostgreSQL.
This API powers authentication, budgets, expenses, income, investments, reminders, group finance, receipt OCR, and forecasting features used by the frontend.

## Tech Stack

- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- Uvicorn

## Project Context

This backend is part of a full-stack project:

- Backend folder: `be/FBE`
- Frontend folder: `FE/FFE`
- Default local flow:
	- Backend on `http://127.0.0.1:8000`
	- Frontend on `http://localhost:5173`

Run this backend first, then start the frontend.

## Prerequisites

- Python 3.10+
- PostgreSQL running locally or remotely
- Virtual environment (recommended)

## Environment Variables

Create `.env` inside `be/FBE`:

```env
DATABASE_URL=postgresql://<username>:<password>@<host>:<port>/<database>
SECRET_KEY=<your-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Installation

```bash
cd be/FBE
python -m venv env
# Windows PowerShell
.\env\Scripts\Activate.ps1
pip install -r requirements_clean.txt
```

If virtual environment already exists:

```bash
cd be/FBE
.\env\Scripts\Activate.ps1
pip install -r requirements_clean.txt
```

## Run (Development)

```bash
cd be/FBE
.\env\Scripts\Activate.ps1
uvicorn main:app --reload
```

API base URL: `http://127.0.0.1:8000`

## API Documentation

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Main Feature Areas

- Auth and JWT session flows
- Budgets and spending limits
- Expenses and income tracking
- Investment portfolio management
- Forecasting and reminders
- Group expense management and settlements
- Receipt OCR and voice-assisted finance inputs
- User settings and profile-related preferences

## Investment API Notes

- `investmentType` accepts only:
	- `stocks`
	- `crypto`
	- `mutual_funds`
	- `fd`
	- `rd`
	- `sip`
	- `gold`
- For backward compatibility, missing `investmentType` defaults to `stocks`.

## Database and Startup Notes

- On startup, `Base.metadata.create_all(...)` creates missing tables.
- Startup migration logic in `main.py` updates legacy `settings` schema when needed.

## Testing Notes

If using FastAPI `TestClient`, install `httpx` in the same environment:

```bash
.\env\Scripts\python.exe -m pip install httpx
```

## Full-Stack Quick Start

1. Start backend:

```bash
cd be/FBE
.\env\Scripts\Activate.ps1
uvicorn main:app --reload
```

2. In a new terminal, start frontend:

```bash
cd FE/FFE
npm install
npm run dev
```

3. Open the app in browser:

- `http://localhost:5173`

Ensure backend stays running for authenticated and data-driven pages.
