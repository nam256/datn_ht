import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

_ADMIN_PROFILE_PATHS = {
    "/api/v1/auth/me",
    "/api/v1/auth/me/password",
    "/api/v1/auth/me/avatar",
}


def admin_profile_ready(user: User) -> bool:
    return bool(user.email and user.phone)


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode({"sub": subject, "exp": expire}, settings.secret_key, algorithm=settings.algorithm)


# Token nhúng trong QR hộ chiếu — ngắn hạn, chỉ mở đúng mã lô
QR_SCAN_TOKEN_HOURS = 4


def create_qr_scan_token(batch_no: str, hours: int = QR_SCAN_TOKEN_HOURS) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=hours)
    return jwt.encode(
        {"sub": batch_no, "exp": expire, "purpose": "qr_scan"},
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def verify_qr_scan_token(token: str, batch_no: str) -> bool:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return False
    return payload.get("purpose") == "qr_scan" and payload.get("sub") == batch_no


def _user_from_token(token: str, request: Request, db: Session) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Phiên đăng nhập không hợp lệ",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username = payload.get("sub")
        if not username:
            raise credentials_exception
    except JWTError as exc:
        raise credentials_exception from exc

    user = db.query(User).filter(User.username == username, User.is_active.is_(True)).first()
    if not user:
        raise credentials_exception
    if (
        user.role == UserRole.admin
        and not admin_profile_ready(user)
        and request.url.path not in _ADMIN_PROFILE_PATHS
    ):
        raise HTTPException(
            status_code=403,
            detail="Hãy lưu Gmail và số điện thoại trong hồ sơ trước khi dùng chức năng khác",
        )
    return user


def get_current_user(
    request: Request,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    return _user_from_token(token, request, db)


def get_stream_user(
    request: Request,
    header_token: Annotated[str | None, Depends(oauth2_scheme_optional)],
    db: Annotated[Session, Depends(get_db)],
    access_token: Annotated[str | None, Query()] = None,
) -> User:
    """SSE không gắn được header. Nhận JWT ở query chỉ trên luồng này."""
    token = header_token or access_token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Phiên đăng nhập không hợp lệ",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _user_from_token(token, request, db)


def require_roles(*roles: UserRole):
    def checker(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in roles and user.role != UserRole.admin:
            raise HTTPException(status_code=403, detail="Không có quyền truy cập")
        return user

    return checker
