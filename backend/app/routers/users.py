from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user, hash_password, require_roles
from app.database import get_db
from app.core.timezone import utc_now
from app.models import PasswordResetRequest, User, UserRole
from app.schemas import PasswordResetFulfill, PasswordResetOut, UserAdminOut, UserAdminUpdate, UserCreate
from app.services.audit import log_action
from app.services.audit_display import describe_user_admin_change, role_label

router = APIRouter(prefix="/users", tags=["users"])


def _reset_out(row: PasswordResetRequest) -> PasswordResetOut:
    account = row.account
    return PasswordResetOut(
        id=row.id,
        username=account.username,
        full_name=account.full_name,
        role=account.role,
        is_active=account.is_active,
        reason=row.reason,
        created_at=row.created_at,
    )


@router.get("/password-requests", response_model=list[PasswordResetOut])
def list_password_requests(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
):
    rows = (
        db.query(PasswordResetRequest)
        .filter(PasswordResetRequest.status == "pending")
        .order_by(PasswordResetRequest.created_at.asc())
        .all()
    )
    return [_reset_out(row) for row in rows]


@router.post("/password-requests/{request_id}/fulfill", response_model=PasswordResetOut)
def fulfill_password_request(
    request_id: int,
    data: PasswordResetFulfill,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    row = db.query(PasswordResetRequest).filter(PasswordResetRequest.id == request_id).first()
    if not row or row.status != "pending":
        raise HTTPException(status_code=404, detail="Không còn yêu cầu này")
    account = row.account
    if account.id == actor.id:
        raise HTTPException(status_code=400, detail="Không tự cấp lại mật khẩu của mình. Quản trị viên còn lại sẽ cấp.")
    account.password_hash = hash_password(data.new_password)
    account.demo_password = data.new_password
    row.status = "done"
    row.resolved_at = utc_now()
    row.resolved_by_id = actor.id
    log_action(
        db,
        actor,
        "PASSWORD_RESET",
        "user",
        entity_id=account.username,
        detail=f"Cấp lại mật khẩu cho {account.full_name} ({account.username}). Lý do: {row.reason}",
    )
    db.commit()
    db.refresh(row)
    return _reset_out(row)


@router.post("/password-requests/{request_id}/dismiss", status_code=204)
def dismiss_password_request(
    request_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    row = db.query(PasswordResetRequest).filter(PasswordResetRequest.id == request_id).first()
    if not row or row.status != "pending":
        raise HTTPException(status_code=404, detail="Không còn yêu cầu này")
    row.status = "dismissed"
    row.resolved_at = utc_now()
    row.resolved_by_id = actor.id
    log_action(
        db,
        actor,
        "UPDATE",
        "user",
        entity_id=row.account.username,
        detail=f"Bỏ qua yêu cầu cấp lại mật khẩu của {row.account.username}.",
    )
    db.commit()


@router.get("", response_model=list[UserAdminOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
):
    return db.query(User).order_by(User.username).all()


@router.post("", response_model=UserAdminOut, status_code=201)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Tên đăng nhập đã tồn tại")
    user = User(
        username=data.username.strip(),
        password_hash=hash_password(data.password),
        full_name=data.full_name.strip(),
        role=data.role,
        is_active=True,
        demo_password=data.password,
    )
    db.add(user)
    log_action(
        db,
        actor,
        "CREATE",
        "user",
        entity_id=user.username,
        detail=f"Tạo tài khoản {user.full_name} ({user.username}) — vai trò {role_label(user.role.value)}.",
    )
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}", response_model=UserAdminOut)
def update_user(
    user_id: int,
    data: UserAdminUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")

    payload = data.model_dump(exclude_unset=True)
    if "is_active" in payload and payload["is_active"] is False and user.id == actor.id:
        raise HTTPException(status_code=400, detail="Không thể tự khóa tài khoản của chính mình")

    if payload.get("is_active") is False and user.role == UserRole.admin:
        other_admins = (
            db.query(User)
            .filter(User.role == UserRole.admin, User.is_active.is_(True), User.id != user.id)
            .count()
        )
        if other_admins == 0:
            raise HTTPException(status_code=400, detail="Không thể khóa admin cuối cùng")

    old_active = user.is_active
    old_role = user.role.value
    old_name = user.full_name

    if "full_name" in payload and payload["full_name"] is not None:
        name = payload["full_name"].strip()
        if not name:
            raise HTTPException(status_code=400, detail="Họ tên không được để trống")
        user.full_name = name
    if "role" in payload and payload["role"] is not None:
        user.role = payload["role"]
    if "is_active" in payload and payload["is_active"] is not None:
        user.is_active = payload["is_active"]

    log_action(
        db,
        actor,
        "UPDATE",
        "user",
        entity_id=user.username,
        detail=describe_user_admin_change(
            username=user.username,
            full_name=user.full_name,
            old_active=old_active,
            new_active=user.is_active,
            old_role=old_role,
            new_role=user.role.value,
            old_name=old_name,
            new_name=user.full_name,
        ),
    )
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")
    if user.id == actor.id:
        raise HTTPException(status_code=400, detail="Không thể xóa tài khoản của chính mình")
    if user.role == UserRole.admin:
        other_admins = (
            db.query(User)
            .filter(User.role == UserRole.admin, User.is_active.is_(True), User.id != user.id)
            .count()
        )
        if other_admins == 0:
            raise HTTPException(status_code=400, detail="Không thể xóa quản trị viên cuối cùng")
    username = user.username
    full_name = user.full_name
    db.delete(user)
    log_action(db, actor, "DELETE", "user", entity_id=username, detail=f"Xóa tài khoản {full_name} ({username}).")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Tài khoản này đã ghi dữ liệu. Hãy khóa thay vì xóa.",
        )
