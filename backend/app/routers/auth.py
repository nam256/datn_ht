from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.core.timezone import utc_now
from app.database import get_db
from app.models import PasswordResetRequest, User, UserRole
from app.schemas import (
    AdminPasswordRecover,
    PasswordChange,
    PasswordResetCreate,
    Token,
    UserOut,
    UserUpdateMe,
)
from app.seed import DEMO_USERS
from app.services.audit import log_action
from app.services.live import announce

router = APIRouter(prefix="/auth", tags=["auth"])


def _clean_email(value: str | None) -> str | None:
    if value is None:
        return None
    email = value.strip().lower()
    if not email:
        return None
    if " " in email or email.count("@") != 1 or "." not in email.split("@", 1)[1]:
        raise HTTPException(status_code=400, detail="Gmail không đúng định dạng")
    return email


def _clean_phone(value: str | None) -> str | None:
    if value is None:
        return None
    digits = "".join(ch for ch in value if ch.isdigit())
    if not digits:
        return None
    if len(digits) < 9 or len(digits) > 15:
        raise HTTPException(status_code=400, detail="Số điện thoại cần từ 9 đến 15 chữ số")
    return digits


def _contact_matches(account: User, contact: str) -> bool:
    raw = contact.strip()
    if "@" in raw:
        email = raw.lower()
        return bool(account.email) and account.email == email
    digits = "".join(ch for ch in raw if ch.isdigit())
    return bool(account.phone) and bool(digits) and account.phone == digits


def _avatar_kind(content: bytes, content_type: str | None) -> str | None:
    declared = (content_type or "").split(";", 1)[0].strip().lower()
    if declared in {"image/heic", "image/heif"} or content[4:12] in {b"ftypheic", b"ftypheif", b"ftypmif1"}:
        return "heic"
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    if declared in {"image/jpeg", "image/jpg", "image/pjpeg"}:
        return "jpg"
    if declared == "image/png":
        return "png"
    if declared == "image/webp":
        return "webp"
    return None

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/pjpeg", "image/png", "image/webp"}
MAX_AVATAR_BYTES = 15_000_000


@router.get("/demo-accounts")
def list_demo_accounts(db: Session = Depends(get_db)):
    """Mọi tài khoản đang hoạt động. Tạo mới hoặc đổi mật khẩu thì thẻ đăng nhập đổi theo."""
    defaults = {username: password for username, password, _name, _role in DEMO_USERS}
    preferred = ["thu_kho", "ky_thuat", "ql_nm", "lab", "attp", "admin"]
    users = db.query(User).filter(User.is_active.is_(True)).all()
    by_name = {user.username: user for user in users}

    def row(user: User) -> dict | None:
        password = user.demo_password or defaults.get(user.username)
        if not password:
            return None
        return {"username": user.username, "password": password, "role": user.role.value}

    rows = []
    seen: set[str] = set()
    for username in preferred:
        user = by_name.get(username)
        if user is None:
            continue
        item = row(user)
        if item:
            rows.append(item)
            seen.add(username)
    extras = sorted((user for user in users if user.username not in seen), key=lambda user: user.username)
    for user in extras:
        item = row(user)
        if item:
            rows.append(item)
    return rows


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Sai tên đăng nhập hoặc mật khẩu")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Tài khoản đã bị khóa")
    return Token(access_token=create_access_token(user.username))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(
    data: UserUpdateMe,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    payload = data.model_dump(exclude_unset=True)
    if "full_name" in payload and payload["full_name"] is not None:
        name = payload["full_name"].strip()
        if not name:
            raise HTTPException(status_code=400, detail="Họ tên không được để trống")
        user.full_name = name
    if "avatar_url" in payload:
        user.avatar_url = payload["avatar_url"]
    if "email" in payload:
        user.email = _clean_email(payload["email"])
    if "phone" in payload:
        user.phone = _clean_phone(payload["phone"])
    if user.role == UserRole.admin and not (user.email and user.phone):
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Quản trị viên phải lưu cả Gmail và số điện thoại",
        )
    log_action(db, user, "UPDATE", "user", entity_id=user.username, detail="Người dùng tự cập nhật hồ sơ")
    db.commit()
    db.refresh(user)
    return user


@router.post("/me/password")
def change_password(
    data: PasswordChange,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Mật khẩu hiện tại không đúng")
    user.password_hash = hash_password(data.new_password)
    user.demo_password = data.new_password
    log_action(db, user, "UPDATE", "user", entity_id=user.username, detail="Người dùng tự đổi mật khẩu")
    db.commit()
    return {"ok": True, "detail": "Đã đổi mật khẩu"}


@router.post("/me/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    content = await file.read()
    if len(content) > MAX_AVATAR_BYTES:
        raise HTTPException(status_code=400, detail="Ảnh đại diện tối đa 15 MB")
    kind = _avatar_kind(content, file.content_type)
    if kind == "heic":
        raise HTTPException(
            status_code=400,
            detail="Ảnh HEIC của điện thoại chưa nhận. Hãy lưu thành JPG rồi chọn lại.",
        )
    if kind is None:
        raise HTTPException(status_code=400, detail="Chỉ chấp nhận ảnh JPG, PNG hoặc WebP")
    ext = {"jpg": ".jpg", "png": ".png", "webp": ".webp"}[kind]
    upload_dir = Path(__file__).resolve().parents[2] / "uploads" / "avatars"
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"user_{user.id}{ext}"
    for old in upload_dir.glob(f"user_{user.id}.*"):
        if old != path:
            old.unlink(missing_ok=True)
    path.write_bytes(content)
    user.avatar_url = f"/uploads/avatars/{path.name}?v={path.stat().st_mtime_ns}"
    log_action(db, user, "UPDATE", "user", entity_id=user.username, detail="Người dùng tự cập nhật ảnh đại diện")
    db.commit()
    db.refresh(user)
    return user


@router.post("/password-requests", status_code=201)
def request_password_reset(data: PasswordResetCreate, db: Session = Depends(get_db)):
    username = data.username.strip()
    reason = data.reason.strip()
    if len(reason) < 5:
        raise HTTPException(status_code=400, detail="Lý do cần ít nhất 5 ký tự")
    account = db.query(User).filter(User.username == username).first()
    if not account:
        raise HTTPException(status_code=404, detail="Không tìm thấy tên đăng nhập này")
    if account.role == UserRole.admin:
        others = (
            db.query(User)
            .filter(User.role == UserRole.admin, User.is_active.is_(True), User.id != account.id)
            .count()
        )
        if others == 0:
            raise HTTPException(
                status_code=400,
                detail="Chỉ còn một quản trị viên đang hoạt động, không có người khác để cấp lại mật khẩu.",
            )
    pending = (
        db.query(PasswordResetRequest)
        .filter(PasswordResetRequest.user_id == account.id, PasswordResetRequest.status == "pending")
        .first()
    )
    if pending:
        pending.reason = reason
        db.commit()
        announce("password_reset", "/users")
        if account.role == UserRole.admin:
            return {"detail": "Đã cập nhật yêu cầu. Quản trị viên còn lại sẽ cấp mật khẩu mới."}
        return {"detail": "Đã cập nhật yêu cầu đang chờ quản trị viên."}
    db.add(PasswordResetRequest(user_id=account.id, reason=reason, status="pending", created_at=utc_now()))
    db.commit()
    announce("password_reset", "/users")
    if account.role == UserRole.admin:
        return {"detail": "Đã gửi cho quản trị viên còn lại. Người đó sẽ cấp mật khẩu mới."}
    return {"detail": "Đã gửi yêu cầu. Quản trị viên sẽ cấp mật khẩu mới."}


@router.post("/admin-password-recovery")
def recover_sole_admin_password(data: AdminPasswordRecover, db: Session = Depends(get_db)):
    username = data.username.strip()
    account = db.query(User).filter(User.username == username).first()
    if not account or account.role != UserRole.admin or not account.is_active:
        raise HTTPException(status_code=400, detail="Chỉ tài khoản quản trị đang hoạt động dùng được cách này")
    if not account.email or not account.phone:
        raise HTTPException(
            status_code=400,
            detail="Hồ sơ quản trị chưa lưu đủ Gmail và số điện thoại.",
        )
    if not _contact_matches(account, data.contact):
        raise HTTPException(status_code=400, detail="Gmail hoặc số điện thoại không khớp hồ sơ")
    account.password_hash = hash_password(data.new_password)
    account.demo_password = data.new_password
    log_action(
        db,
        account,
        "PASSWORD_RESET",
        "user",
        entity_id=account.username,
        detail="Quản trị viên đặt lại mật khẩu bằng Gmail hoặc số điện thoại đã lưu.",
    )
    db.commit()
    return {"detail": "Đã đặt mật khẩu mới. Hãy đăng nhập lại."}
