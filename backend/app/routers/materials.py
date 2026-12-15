from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_roles
from app.database import get_db
from app.models import Material, MaterialType, User, UserRole
from app.schemas import MaterialCreate, MaterialOut, MaterialUpdate
from app.services.audit import log_action

router = APIRouter(prefix="/materials", tags=["materials"])

MAX_IMAGE_BYTES = 15_000_000


def _image_kind(content: bytes, content_type: str | None) -> str | None:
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


@router.get("", response_model=list[MaterialOut])
def list_materials(
    type: MaterialType | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Material).filter(Material.is_active.is_(True))
    if type:
        q = q.filter(Material.type == type)
    return q.order_by(Material.code).all()


@router.post("", response_model=MaterialOut, status_code=201)
def create_material(
    data: MaterialCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ql_nm)),
):
    if db.query(Material).filter(Material.code == data.code).first():
        raise HTTPException(status_code=400, detail="Mã vật tư đã tồn tại")
    item = Material(**data.model_dump())
    db.add(item)
    log_action(db, user, "CREATE", "material", detail=data.code)
    db.commit()
    db.refresh(item)
    return item


@router.get("/{material_id}", response_model=MaterialOut)
def get_material(material_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    item = db.query(Material).filter(Material.id == material_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    return item


@router.patch("/{material_id}", response_model=MaterialOut)
def update_material(
    material_id: int,
    data: MaterialUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ql_nm)),
):
    item = db.query(Material).filter(Material.id == material_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    payload = data.model_dump(exclude_unset=True)
    for key, value in payload.items():
        setattr(item, key, value)
    log_action(db, user, "UPDATE", "material", entity_id=str(item.id), detail=item.code)
    db.commit()
    db.refresh(item)
    return item


@router.post("/{material_id}/image", response_model=MaterialOut)
async def upload_material_image(
    material_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ql_nm)),
):
    item = db.query(Material).filter(Material.id == material_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    content = await file.read()
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=400, detail="Ảnh vật tư tối đa 15 MB")
    kind = _image_kind(content, file.content_type)
    if kind == "heic":
        raise HTTPException(
            status_code=400,
            detail="Ảnh HEIC của điện thoại chưa nhận. Hãy lưu thành JPG rồi chọn lại.",
        )
    if kind is None:
        raise HTTPException(status_code=400, detail="Chỉ chấp nhận ảnh JPG, PNG hoặc WebP")
    ext = {"jpg": ".jpg", "png": ".png", "webp": ".webp"}[kind]
    upload_dir = Path(__file__).resolve().parents[2] / "uploads" / "materials"
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"material_{item.id}{ext}"
    for old in upload_dir.glob(f"material_{item.id}.*"):
        if old != path:
            old.unlink(missing_ok=True)
    path.write_bytes(content)
    item.image_url = f"/uploads/materials/{path.name}?v={path.stat().st_mtime_ns}"
    log_action(db, user, "UPDATE", "material", entity_id=str(item.id), detail=f"{item.code} image")
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{material_id}/image", response_model=MaterialOut)
def delete_material_image(
    material_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ql_nm)),
):
    item = db.query(Material).filter(Material.id == material_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    if item.image_url:
        raw = item.image_url.split("?", 1)[0]
        if raw.startswith("/uploads/materials/"):
            name = Path(raw).name
            if name.startswith("material_"):
                path = Path(__file__).resolve().parents[2] / "uploads" / "materials" / name
                if path.is_file():
                    path.unlink()
    item.image_url = None
    log_action(db, user, "UPDATE", "material", entity_id=str(item.id), detail=f"{item.code} xóa ảnh")
    db.commit()
    db.refresh(item)
    return item
