# auth/dependencies.py
from fastapi import Depends, HTTPException, Header, Cookie
import jwt
from authentication.jwt_handler import decode_access_token

def get_current_user(access_token: str | None = Cookie(default=None)) -> dict:
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        payload = decode_access_token(access_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired, please log in again")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {"id": int(payload["sub"]), "username": payload["username"]}