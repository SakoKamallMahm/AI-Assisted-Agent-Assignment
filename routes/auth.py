# routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, status
from sqlmodel import Session, select
from schemas import UserRegister, UserLogin
from models import User, RefreshToken
from repositry import auth
from database import get_session
from authentication.refresh_tokens import rotate_refresh_token
from authentication.jwt_handler import create_access_token
from authentication.dependencies import get_current_user

router = APIRouter(
    prefix="/auth", 
    tags=["Auth"]
    )

@router.post("/register")
def register_user(user_in: UserRegister, session: Session = Depends(get_session)):
    return auth.register(user_in, session)

@router.post("/login")
def login_user(credentials: UserLogin, response: Response, session: Session = Depends(get_session)):
    result = auth.login(credentials, session)
    response.set_cookie(
        key="access_token",
        value=result["access_token"],
        httponly=True,       # JavaScript cannot read this — the whole point
        secure=True,         # only sent over HTTPS — set False only for local http:// testing
        samesite="lax",      # blocks the cookie being sent on most cross-site requests — your main CSRF defense
        max_age=60 * 60,      # match your access token's actual expiry, in seconds
    )
    response.set_cookie(
        key="refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=2 * 24 * 60 * 60,
        path="/auth/refresh",  # only sent to the refresh endpoint — narrows exposure further
    )
    # NOTE: Added HttpOnly cookies
    return {"detail": "Logged in"}  # no tokens in the body anymore — they're in cookies now

@router.post("/refresh")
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
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }
    
# NOTE: Right now your "logout" is purely client-side — it just deletes the token from localStorage
# That's fine for the access token (it'll simply expire soon anyway), 
# but the refresh token should be explicitly killed server-side too
# so it can't be used again even if someone captured it earlier:

@router.post("/logout")
def logout(body: dict, session: Session = Depends(get_session)):
    token = body.get("refresh_token")
    record = session.exec(select(RefreshToken).where(RefreshToken.token == token)).first()
    if record:
        record.revoked = True
        session.add(record)
        session.commit()
    return {"detail": "Logged out"}

# NOTE: Added Device/Session tracking for user

@router.get("/sessions")
def list_sessions(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    tokens = session.exec(
        select(RefreshToken).where(
            RefreshToken.user_id == current_user["id"],
            RefreshToken.revoked == False,
        )
    ).all()
    return [
        {"id": t.id, "user_agent": t.user_agent, "ip_address": t.ip_address, "created_at": t.created_at}
        for t in tokens
    ]

@router.delete("/sessions/{session_id}")
def revoke_session(session_id: int, current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    record = session.get(RefreshToken, session_id)
    if not record or record.user_id != current_user["id"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    record.revoked = True
    session.add(record)
    session.commit()
    return {"detail": "Session revoked"}