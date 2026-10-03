# auth/jwt_handler.py
import os
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from pathlib import Path
from config import settings

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

# NOTE: To properly generate a random string as JWT_SECRET use : python -c "import secrets; print(secrets.token_hex(32))"

SECRET_KEY = settings.jwt_secret  # add a long random string to your .env
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 1

def create_access_token(user_id: int, username: str) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  # raises jwt.PyJWTError if invalid/expired