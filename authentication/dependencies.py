# auth/dependencies.py
from fastapi import Depends, HTTPException, Header, Cookie, Request, status
import jwt
from authentication.jwt_handler import decode_access_token

def get_current_user(access_token: str | None = Cookie(default=None)) -> dict:
    if not access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    try:
        payload = decode_access_token(access_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired, please log in again")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    return {"id": int(payload["sub"]), "username": payload["username"]}

def verify_csrf(request: Request, x_csrf_token: str = Header(...)) -> None:
    cookie_token = request.cookies.get("csrf_token")
    if not cookie_token or cookie_token != x_csrf_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF check failed")