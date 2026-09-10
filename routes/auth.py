# routes/auth.py
from fastapi import APIRouter, Depends, Response, Request
from sqlmodel import Session
from schemas import UserRegister, UserLogin
from repositry import auth
from database import get_session
from authentication.dependencies import get_current_user

router = APIRouter(
    prefix="/auth", 
    tags=["Auth"]
    )

@router.post("/register")
def register_user(user_in: UserRegister, session: Session = Depends(get_session)):
    return auth.register(user_in, session)

@router.post("/login")
async def login_user(credentials: UserLogin, request: Request, response: Response, session: Session = Depends(get_session)):
    await auth.check_rate_limit(f"login_attempts:{credentials.username}", max_attempts=5, window_seconds=300)
    result = auth.login(credentials, session, request)
    response.set_cookie(
        key="access_token",
        value=result["access_token"],
        httponly=True,       # JavaScript cannot read this — the whole point
        secure=False,         # only sent over HTTPS — set False only for local http:// testing
        samesite="lax",      # blocks the cookie being sent on most cross-site requests — your main CSRF defense
        max_age=60 * 60,      # match your access token's actual expiry, in seconds
    )
    response.set_cookie(
        key="refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=2 * 24 * 60 * 60,
        path="/auth/refresh",  # only sent to the refresh endpoint — narrows exposure further
    )
    # NOTE: Added HttpOnly cookies
    return {"detail": "Logged in"}  # no tokens in the body anymore — they're in cookies now

@router.post("/refresh")
async def refresh(body: dict, request: Request, session: Session = Depends(get_session)):
    client_ip = request.client.host if request.client else "unknown"
    await auth.check_rate_limit(f"refresh_attempts:{client_ip}", max_attempts=20, window_seconds=60)
    return auth.refresh(body, request, session)
    
# NOTE: Right now your "logout" is purely client-side — it just deletes the token from localStorage
# That's fine for the access token (it'll simply expire soon anyway), 
# but the refresh token should be explicitly killed server-side too
# so it can't be used again even if someone captured it earlier:

@router.post("/logout")
def logout(body: dict, session: Session = Depends(get_session)):
    return auth.logout(body, session)

# NOTE: Added Device/Session tracking for user

@router.get("/sessions")
def list_sessions(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    return auth.list_sessions(current_user, session)

@router.delete("/sessions/{session_id}")
def revoke_session(session_id: int, current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    return auth.revoke_session(session_id, current_user, session)

# Next endpoint to work on:
# @router.post("/logout-all")
# def logout_all_sessions(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
#     tokens = session.exec(select(RefreshToken).where(RefreshToken.user_id == current_user["id"])).all()
#     for t in tokens:
#         t.revoked = True
#         session.add(t)
#     session.commit()
#     return {"detail": "Logged out of all sessions"}