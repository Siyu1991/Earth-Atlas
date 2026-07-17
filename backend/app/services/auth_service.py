from datetime import datetime
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import (
    hash_password, verify_password, create_access_token, create_refresh_token, decode_token
)


def register_user(db: Session, email: str, username: str, password: str, display_name: str = None) -> User:
    existing = db.query(User).filter(
        (User.email == email) | (User.username == username)
    ).first()
    if existing:
        if existing.email == email:
            raise ValueError("Email already registered")
        raise ValueError("Username already taken")

    user = User(
        email=email,
        username=username,
        display_name=display_name or username,
        password_hash=hash_password(password),
        auth_provider="email",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user or not user.password_hash:
        raise ValueError("Invalid email or password")
    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")
    if not user.is_active:
        raise ValueError("Account is deactivated")
    return user


def create_tokens(user: User) -> dict:
    access_token = create_access_token(data={"sub": user.id, "email": user.email})
    refresh_token = create_refresh_token(data={"sub": user.id})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


def refresh_access_token(db: Session, refresh_token: str) -> dict:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise ValueError("Invalid refresh token")
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise ValueError("User not found or inactive")
    return create_tokens(user)


def oauth_login(db: Session, provider: str, provider_id: str, email: str = None, display_name: str = None) -> User:
    user = db.query(User).filter(
        User.auth_provider == provider,
        User.auth_provider_id == provider_id,
    ).first()
    if user:
        return user

    if email:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            existing.auth_provider = provider
            existing.auth_provider_id = provider_id
            db.commit()
            db.refresh(existing)
            return existing

    username = email.split("@")[0] if email else f"{provider}_{provider_id[:8]}"
    counter = 1
    base_username = username
    while db.query(User).filter(User.username == username).first():
        username = f"{base_username}{counter}"
        counter += 1

    user = User(
        email=email or f"{provider}_{provider_id}@placeholder.com",
        username=username,
        display_name=display_name or username,
        auth_provider=provider,
        auth_provider_id=provider_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
