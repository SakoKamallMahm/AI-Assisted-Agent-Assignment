# routes/auth.py
from fastapi import APIRouter, Depends
from sqlmodel import Session
from schemas import UserRegister, UserLogin
from repositry import auth
from database import get_session

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
def register_user(user_in: UserRegister, session: Session = Depends(get_session)):
    return auth.register(user_in, session)

@router.post("/login")
def login_user(credentials: UserLogin, session: Session = Depends(get_session)):
    return auth.login(credentials, session)