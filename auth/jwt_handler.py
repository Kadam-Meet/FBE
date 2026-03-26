from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import os
from typing import Final

load_dotenv()

# 🔐 Load environment variables
_secret_key = os.getenv("JWT_SECRET_KEY")
_algorithm = os.getenv("JWT_ALGORITHM")
_expire_minutes = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")

# 🚨 Validate immediately (fail fast)
if _secret_key is None:
    raise ValueError("JWT_SECRET_KEY is not set in .env")

if _algorithm is None:
    raise ValueError("JWT_ALGORITHM is not set in .env")

if _expire_minutes is None:
    raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES is not set in .env")

# ✅ Now they are guaranteed values
SECRET_KEY: Final[str] = _secret_key
ALGORITHM: Final[str] = _algorithm
ACCESS_TOKEN_EXPIRE_MINUTES: Final[int] = int(_expire_minutes)
PASSWORD_RESET_EXPIRE_MINUTES: Final[int] = int(os.getenv("PASSWORD_RESET_EXPIRE_MINUTES", "30"))


def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def create_password_reset_token(email: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=PASSWORD_RESET_EXPIRE_MINUTES)
    payload = {
        "sub": email,
        "type": "password_reset",
        "exp": expire,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_password_reset_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "password_reset":
            return None
        email = payload.get("sub")
        if not isinstance(email, str):
            return None
        return email
    except JWTError:
        return None