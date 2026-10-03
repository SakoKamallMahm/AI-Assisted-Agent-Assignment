from fastapi import HTTPException, Request, Response, Depends, status
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError
from models import User, RefreshToken
from database import get_session
from config import settings
from schemas import UserRegister, UserLogin
from logging_config import logger
from authentication.hashing import hash_password, verify_password
from authentication.jwt_handler import create_access_token
from authentication.refresh_tokens import create_refresh_token, rotate_refresh_token
from authentication.dependencies import get_current_user
from redis_client import r
import secrets



# NOTE: This adds Rate Limiting to a user logging in too many times
async def check_rate_limit(key: str, max_attempts: int, window_seconds: int, request: Request):
    current = await r.incr(key)
    if current == 1:
        await r.expire(key, window_seconds)
    if current > max_attempts:
        logger.warning("rate_limit_hit", endpoint="/auth/refresh", ip=request.client.host if request.client else None, attempts=current)
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many attempts, try again later")

def register(user_in: UserRegister, session: Session):
    existing = session.exec(select(User).where(User.username == user_in.username)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
    user = User(username=user_in.username, hashed_password=hash_password(user_in.password))
    try:
        session.add(user)
        session.commit()
        session.refresh(user)
    except SQLAlchemyError:
        session.rollback()
        raise
    return {"id": user.id, "username": user.username}  # never return hashed_password

def login(credentials: UserLogin, session: Session, request: Request, response: Response):
    logger.info(
        "login_attempt",
        username=credentials.username,
        success=False,
        ip=request.client.host if request.client else None,
    )
    user = session.exec(select(User).where(User.username == credentials.username)).first()

    # Deliberately vague error either way — don't reveal whether the username exists
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    user_id = user.id
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    access_token = create_access_token(user_id=user_id, username=user.username)
    refresh_token = create_refresh_token(session, user_id=user_id, request=request)  # new family — fresh login
    csrf_token = secrets.token_urlsafe(32)
    
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,       # JavaScript cannot read this — the whole point
        secure=settings.cookie_secure,         # only sent over HTTPS — set False only for local http:// testing
        samesite="lax",      # blocks the cookie being sent on most cross-site requests — your main CSRF defense
        max_age=60 * 60,      # match your access token's actual expiry, in seconds
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=2 * 24 * 60 * 60,
        path="/auth",  # only sent to the auth endpoint — narrows exposure further
    )
    response.set_cookie(
        "csrf_token", 
        csrf_token, 
        httponly=False, # NOTE: csrf_token cookie must be available to JavaScript, meaning it cannot be HttpOnly.
        secure=True, 
        samesite="lax"
    )
    
    # NOTE: Added HttpOnly cookies
    return {
        "token_type": "bearer",
    }
    
def refresh(body: dict, request: Request, session: Session = Depends(get_session)):
    old_token = body.get("refresh_token")
    if not old_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token required")

    try:
        new_refresh_token, user_id = rotate_refresh_token(session, old_token, request)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    user = session.get(User, user_id)
    if user is None or user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    new_access_token = create_access_token(user_id=user.id, username=user.username)

    return {
        "token_type": "bearer",
    }
    
def logout(request: Request, response: Response,session: Session = Depends(get_session)):
    refresh_token = request.cookies.get("refresh_token")
    print("Logout refresh token:", refresh_token)
    if refresh_token:
        record = session.exec(select(RefreshToken).where(RefreshToken.token == refresh_token)).first()
        if record:
            record.revoked = True
            try:
                session.add(record)
                session.commit()
            except SQLAlchemyError:
                session.rollback()
                raise
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    response.delete_cookie("csrf_token")
    return {"detail": "Logged out"}

def list_sessions(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    tokens = session.exec(
        select(RefreshToken).where(
            RefreshToken.user_id == current_user["id"],
            RefreshToken.revoked == False,
        )).all()
    return [
        {"id": t.id, "user_agent": t.user_agent, "ip_address": t.ip_address, "created_at": t.created_at}
        for t in tokens
    ]
    
def revoke_session(session_id: int, current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    record = session.get(RefreshToken, session_id)
    if not record or record.user_id != current_user["id"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    record.revoked = True
    try:
        session.add(record)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    return {"detail": "Session revoked"}

def logout_all_sessions(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    tokens = session.exec(select(RefreshToken).where(RefreshToken.user_id == current_user["id"])).all()
    try:
        for t in tokens:
            t.revoked = True
            session.add(t)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    return {"detail": "Logged out of all sessions"}