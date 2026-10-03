# authentication/refresh_tokens.py
from fastapi import Request
from sqlalchemy.exc import SQLAlchemyError
import secrets
from datetime import datetime, timedelta, timezone
from logging_config import logger
from sqlmodel import Session, select
from models import RefreshToken

REFRESH_TOKEN_EXPIRE_DAYS = 2

def create_refresh_token(session: Session, user_id: int, request: Request, family_id: str | None = None) -> str:
    raw_token = secrets.token_urlsafe(48)
    family_id = family_id or secrets.token_urlsafe(16)  # new family if this is a fresh login

    record = RefreshToken(
        token=raw_token,
        user_id=user_id,
        family_id=family_id,
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=request.headers.get("user-agent", "unknown"),
        ip_address=request.client.host if request.client else "unknown",
    )
    try:
        session.add(record)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    return raw_token

def rotate_refresh_token(session: Session, old_token: str, request: Request) -> tuple[str, int]:
    """Validates an incoming refresh token, revokes it, and issues a new one in the same family.
    Returns (new_refresh_token, user_id). Raises ValueError on any invalid/reused/expired token."""

    record = session.exec(select(RefreshToken).where(RefreshToken.token == old_token)).first()

    if record is None:
        raise ValueError("Refresh token not recognized")

    if record.revoked:
        # This token was already used once before — reuse detected.
        # Revoke the ENTIRE family: every token descended from this login.
        logger.warning("refresh_reuse_detected", family_id=record.family_id, user_id=record.user_id)
        family_tokens = session.exec(
            select(RefreshToken).where(RefreshToken.family_id == record.family_id)
        ).all()
        try:
            for t in family_tokens:
                t.revoked = True
                session.add(t)
            session.commit()
        except SQLAlchemyError:
            session.rollback()
            raise
        raise ValueError("Refresh token reuse detected — all sessions from this login revoked")

    if record.expires_at < datetime.now(timezone.utc):
        raise ValueError("Refresh token expired")

    # Valid — rotate: revoke this one, issue a new one in the same family
    record.revoked = True
    try:
        session.add(record)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    new_token = create_refresh_token(session, record.user_id, request=request, family_id=record.family_id)
    return new_token, record.user_id

# NOTE: Refresh tokens don't need to be JWTs at all
# they can be a plain random string, since all the "meaning" (who it belongs to, when it expires) lives in your database row
# not encoded in the token itself. A random string is simpler and, arguably, a cleaner separation of concerns.