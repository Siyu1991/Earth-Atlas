from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_user, require_user
from app.schemas.user import (
    UserCreate, UserLogin, UserResponse, TokenResponse,
    TokenRefresh, WechatLogin, GoogleLogin, AppleLogin,
)
from app.services import auth_service
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    try:
        user = auth_service.register_user(db, data.email, data.username, data.password, data.display_name)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    try:
        user = auth_service.authenticate_user(db, data.email, data.password)
        tokens = auth_service.create_tokens(user)
        return TokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            user=UserResponse.model_validate(user),
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/login/wechat", response_model=TokenResponse)
def login_wechat(data: WechatLogin, db: Session = Depends(get_db)):
    mock_id = f"wechat_{data.code}"
    user = auth_service.oauth_login(db, "wechat", mock_id, email=f"wechat_{data.code}@mock.com")
    tokens = auth_service.create_tokens(user)
    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse.model_validate(user),
    )


@router.post("/login/google", response_model=TokenResponse)
def login_google(data: GoogleLogin, db: Session = Depends(get_db)):
    mock_id = f"google_{data.token[:16]}"
    user = auth_service.oauth_login(db, "google", mock_id, email=f"google_{data.token[:8]}@mock.com")
    tokens = auth_service.create_tokens(user)
    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse.model_validate(user),
    )


@router.post("/login/apple", response_model=TokenResponse)
def login_apple(data: AppleLogin, db: Session = Depends(get_db)):
    mock_id = f"apple_{data.token[:16]}"
    user = auth_service.oauth_login(db, "apple", mock_id, email=f"apple_{data.token[:8]}@mock.com")
    tokens = auth_service.create_tokens(user)
    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(data: TokenRefresh, db: Session = Depends(get_db)):
    try:
        tokens = auth_service.refresh_access_token(db, data.refresh_token)
        from app.core.security import decode_token
        payload = decode_token(data.refresh_token)
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == user_id).first()
        return TokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            user=UserResponse.model_validate(user),
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(require_user)):
    return current_user
