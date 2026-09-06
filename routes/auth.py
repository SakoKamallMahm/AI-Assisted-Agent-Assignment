# routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from schemas import UserRegister, UserLogin
from models import User, RefreshToken
from repositry import auth
from database import get_session
from authentication.refresh_tokens import rotate_refresh_token
from authentication.jwt_handler import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
def register_user(user_in: UserRegister, session: Session = Depends(get_session)):
    return auth.register(user_in, session)

@router.post("/login")
def login_user(credentials: UserLogin, session: Session = Depends(get_session)):
    return auth.login(credentials, session)

@router.post("/refresh")
def refresh(body: dict, session: Session = Depends(get_session)):
    old_token = body.get("refresh_token")
    if not old_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token required")

    try:
        new_refresh_token, user_id = rotate_refresh_token(session, old_token)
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