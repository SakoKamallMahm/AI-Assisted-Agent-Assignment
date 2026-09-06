from fastapi import HTTPException
from sqlmodel import Session, select
from models import User
from schemas import UserRegister, UserLogin
from authentication.hashing import hash_password, verify_password
from authentication.jwt_handler import create_access_token
from authentication.refresh_tokens import create_refresh_token

def register(user_in: UserRegister, session: Session):
    existing = session.exec(select(User).where(User.username == user_in.username)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username already taken")

    user = User(username=user_in.username, hashed_password=hash_password(user_in.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"id": user.id, "username": user.username}  # never return hashed_password

def login(credentials: UserLogin, session: Session):
    user = session.exec(select(User).where(User.username == credentials.username)).first()

    # Deliberately vague error either way — don't reveal whether the username exists
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    user_id = user.id
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    access_token = create_access_token(user_id=user_id, username=user.username)
    refresh_token = create_refresh_token(session, user_id=user_id)  # new family — fresh login
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }