import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from database import engine, Base
from routes import auth_routes
from routes import income_routes
from routes import expense_routes
from routes import receipt_routes
from routes import voice_routes
from routes import budget_routes
from routes import forecast_routes
from routes import group_routes
from routes import investment_routes
from routes import reminder_routes
from routes import settings_routes
from models import group_settlement_model
from models import group_expense_split_model
from models import settings_model



def run_schema_migrations() -> None:
    """Apply lightweight schema fixes for existing databases."""
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE investments ADD COLUMN IF NOT EXISTS investment_type VARCHAR NOT NULL DEFAULT 'stocks'"))
        conn.execute(text("ALTER TABLE investments ADD COLUMN IF NOT EXISTS buy_date TIMESTAMPTZ DEFAULT NOW()"))
        conn.execute(text("ALTER TABLE investments ADD COLUMN IF NOT EXISTS sell_date TIMESTAMPTZ"))
        conn.execute(text("ALTER TABLE investments ADD COLUMN IF NOT EXISTS status VARCHAR"))
        conn.execute(text("ALTER TABLE investments ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT NOW()"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS avatar_url VARCHAR"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS default_currency VARCHAR NOT NULL DEFAULT 'INR'"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS date_format VARCHAR NOT NULL DEFAULT 'DD/MM/YYYY'"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS theme VARCHAR NOT NULL DEFAULT 'system'"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS email_notifications BOOLEAN NOT NULL DEFAULT TRUE"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS push_notifications BOOLEAN NOT NULL DEFAULT TRUE"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS bill_reminders BOOLEAN NOT NULL DEFAULT TRUE"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS weekly_report BOOLEAN NOT NULL DEFAULT FALSE"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS budget_alerts BOOLEAN NOT NULL DEFAULT TRUE"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT NOW()"))
        conn.execute(text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT NOW()"))
        conn.execute(text("ALTER TABLE expenses ADD COLUMN IF NOT EXISTS claim_status VARCHAR NOT NULL DEFAULT 'pending'"))
        conn.execute(text("ALTER TABLE expenses ADD COLUMN IF NOT EXISTS is_reimbursable BOOLEAN NOT NULL DEFAULT TRUE"))



# 🔹 Create database tables
Base.metadata.create_all(bind=engine)
run_schema_migrations()

# 🔹 Initialize app
app = FastAPI(
    title="Finance API",
    version="1.0.0"
)

frontend_origins_env = os.getenv("FRONTEND_ORIGINS")
frontend_origins = (
    [origin.strip() for origin in frontend_origins_env.split(",") if origin.strip()]
    if frontend_origins_env
    else [
        "https://finance-al5rfgdva-kadam-meets-projects.vercel.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
)

render_origins_env = os.getenv("RENDER_ORIGINS")
render_origins = (
    [origin.strip() for origin in render_origins_env.split(",") if origin.strip()]
    if render_origins_env
    else ["https://*.onrender.com"]
)

# 🔹 CORS (important for frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$|^https://.*\.(onrender\.com|vercel\.app)$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔹 Include routers
app.include_router(auth_routes.router)
app.include_router(income_routes.router)
app.include_router(expense_routes.router)
app.include_router(receipt_routes.router)
app.include_router(voice_routes.router)
app.include_router(budget_routes.router)
app.include_router(forecast_routes.router)
app.include_router(group_routes.router)
app.include_router(investment_routes.router)
app.include_router(reminder_routes.router)
app.include_router(settings_routes.router)

# 🔹 Root endpoint
@app.get("/")
def home():
    return {"message": "Finance API Running Successfully 🚀"}

# 🔹 Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "OK"}