import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.seed import seed_database


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    seed_database(db)
    db.close()

    def override():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _token(client, username, password):
    r = client.post("/api/v1/auth/login", data={"username": username, "password": password})
    assert r.status_code == 200
    return r.json()["access_token"]


def test_non_admin_cannot_list_users(client):
    token = _token(client, "thu_kho", "kho123")
    r = client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_admin_lists_and_creates_user(client):
    token = _token(client, "admin", "admin123")
    listed = client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert listed.status_code == 200
    assert isinstance(listed.json(), list)
    assert any(u["username"] == "admin" for u in listed.json())

    created = client.post(
        "/api/v1/users",
        json={
            "username": "nhanvien1",
            "password": "nv123456",
            "full_name": "Nhân viên 1",
            "role": "thu_kho",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert created.status_code == 201
    body = created.json()
    assert body["username"] == "nhanvien1"
    assert body["role"] == "thu_kho"
    assert body["is_active"] is True

    login = client.post(
        "/api/v1/auth/login",
        data={"username": "nhanvien1", "password": "nv123456"},
    )
    assert login.status_code == 200
    cards = client.get("/api/v1/auth/demo-accounts")
    assert cards.status_code == 200
    created_card = next(row for row in cards.json() if row["username"] == "nhanvien1")
    assert created_card["password"] == "nv123456"
    assert created_card["role"] == "thu_kho"


def test_admin_can_delete_a_new_account(client):
    token = _token(client, "admin", "admin123")
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(
        "/api/v1/users",
        json={"username": "xoa1", "password": "xoa12345", "full_name": "Xóa 1", "role": "thu_kho"},
        headers=headers,
    )
    assert created.status_code == 201
    user_id = created.json()["id"]
    me = client.get("/api/v1/auth/me", headers=headers)
    blocked = client.delete(f"/api/v1/users/{me.json()['id']}", headers=headers)
    assert blocked.status_code == 400
    removed = client.delete(f"/api/v1/users/{user_id}", headers=headers)
    assert removed.status_code == 204
    cards = client.get("/api/v1/auth/demo-accounts").json()
    assert all(row["username"] != "xoa1" for row in cards)


def test_admin_can_deactivate_user(client):
    token = _token(client, "admin", "admin123")
    created = client.post(
        "/api/v1/users",
        json={
            "username": "tamkhoa",
            "password": "tk123456",
            "full_name": "Tạm khóa",
            "role": "lab",
        },
        headers={"Authorization": f"Bearer {token}"},
    ).json()

    patched = client.patch(
        f"/api/v1/users/{created['id']}",
        json={"is_active": False},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patched.status_code == 200
    assert patched.json()["is_active"] is False

    login = client.post(
        "/api/v1/auth/login",
        data={"username": "tamkhoa", "password": "tk123456"},
    )
    assert login.status_code == 403


def test_material_image_url_update(client):
    admin = _token(client, "admin", "admin123")
    mats = client.get("/api/v1/materials", headers={"Authorization": f"Bearer {admin}"}).json()
    assert mats
    mid = mats[0]["id"]
    assert "image_url" in mats[0]

    updated = client.patch(
        f"/api/v1/materials/{mid}",
        json={"image_url": "https://example.com/mat.png"},
        headers={"Authorization": f"Bearer {admin}"},
    )
    assert updated.status_code == 200
    assert updated.json()["image_url"] == "https://example.com/mat.png"

    inv = client.get("/api/v1/stock/inventory", headers={"Authorization": f"Bearer {admin}"})
    assert inv.status_code == 200
    row = next(item for item in inv.json() if item["material_id"] == mid)
    assert row["image_url"] == "https://example.com/mat.png"


def test_material_image_delete(client):
    admin = _token(client, "admin", "admin123")
    mats = client.get("/api/v1/materials", headers={"Authorization": f"Bearer {admin}"}).json()
    mid = mats[0]["id"]
    client.patch(
        f"/api/v1/materials/{mid}",
        json={"image_url": "/uploads/materials/demo.png"},
        headers={"Authorization": f"Bearer {admin}"},
    )
    deleted = client.delete(
        f"/api/v1/materials/{mid}/image",
        headers={"Authorization": f"Bearer {admin}"},
    )
    assert deleted.status_code == 200
    assert deleted.json()["image_url"] is None


def test_department_asks_admin_to_reset_password(client):
    asked = client.post(
        "/api/v1/auth/password-requests",
        json={"username": "lab", "reason": "Quên mật khẩu sau kỳ nghỉ"},
    )
    assert asked.status_code == 201
    blocked = client.post(
        "/api/v1/auth/password-requests",
        json={"username": "admin", "reason": "Quản trị quên mật khẩu"},
    )
    assert blocked.status_code == 400

    thu = _token(client, "thu_kho", "kho123")
    denied = client.get("/api/v1/users/password-requests", headers={"Authorization": f"Bearer {thu}"})
    assert denied.status_code == 403

    admin = _token(client, "admin", "admin123")
    headers = {"Authorization": f"Bearer {admin}"}
    pending = client.get("/api/v1/users/password-requests", headers=headers)
    assert pending.status_code == 200
    row = next(item for item in pending.json() if item["username"] == "lab")
    assert row["reason"] == "Quên mật khẩu sau kỳ nghỉ"

    done = client.post(
        f"/api/v1/users/password-requests/{row['id']}/fulfill",
        json={"new_password": "lab9999"},
        headers=headers,
    )
    assert done.status_code == 200
    login = client.post("/api/v1/auth/login", data={"username": "lab", "password": "lab9999"})
    assert login.status_code == 200
    cards = client.get("/api/v1/auth/demo-accounts").json()
    lab_card = next(item for item in cards if item["username"] == "lab")
    assert lab_card["password"] == "lab9999"
    empty = client.get("/api/v1/users/password-requests", headers=headers)
    assert all(item["username"] != "lab" for item in empty.json())


def test_admin_forgot_password_goes_to_the_other_admin(client):
    admin = _token(client, "admin", "admin123")
    headers = {"Authorization": f"Bearer {admin}"}
    created = client.post(
        "/api/v1/users",
        json={"username": "qtv2", "password": "qtv12345", "full_name": "Quản trị 2", "role": "admin"},
        headers=headers,
    )
    assert created.status_code == 201
    asked = client.post(
        "/api/v1/auth/password-requests",
        json={"username": "admin", "reason": "Quản trị quên mật khẩu"},
    )
    assert asked.status_code == 201
    other = _token(client, "qtv2", "qtv12345")
    other_headers = {"Authorization": f"Bearer {other}"}
    saved = client.patch(
        "/api/v1/auth/me",
        json={"email": "qtv2@gmail.com", "phone": "0912345678"},
        headers=other_headers,
    )
    assert saved.status_code == 200
    pending = client.get("/api/v1/users/password-requests", headers=other_headers).json()
    row = next(item for item in pending if item["username"] == "admin")
    self_reset = client.post(
        f"/api/v1/users/password-requests/{row['id']}/fulfill",
        json={"new_password": "admin999"},
        headers=headers,
    )
    assert self_reset.status_code == 400
    done = client.post(
        f"/api/v1/users/password-requests/{row['id']}/fulfill",
        json={"new_password": "admin999"},
        headers=other_headers,
    )
    assert done.status_code == 200
    login = client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin999"})
    assert login.status_code == 200


def test_sole_admin_resets_with_saved_email_or_phone(client):
    token = _token(client, "admin", "admin123")
    saved = client.patch(
        "/api/v1/auth/me",
        json={"email": "QuanTri@gmail.com", "phone": "0901 234 567"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert saved.status_code == 200
    assert saved.json()["email"] == "quantri@gmail.com"
    assert saved.json()["phone"] == "0901234567"

    wrong = client.post(
        "/api/v1/auth/admin-password-recovery",
        json={"username": "admin", "contact": "sai@gmail.com", "new_password": "admin888"},
    )
    assert wrong.status_code == 400
    by_phone = client.post(
        "/api/v1/auth/admin-password-recovery",
        json={"username": "admin", "contact": "0901234567", "new_password": "admin888"},
    )
    assert by_phone.status_code == 200
    login = client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin888"})
    assert login.status_code == 200

    other = client.post(
        "/api/v1/users",
        json={"username": "qtv3", "password": "qtv12345", "full_name": "Quản trị 3", "role": "admin"},
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert other.status_code == 201
    still = client.post(
        "/api/v1/auth/admin-password-recovery",
        json={"username": "admin", "contact": "quantri@gmail.com", "new_password": "admin777"},
    )
    assert still.status_code == 200
    again = client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin777"})
    assert again.status_code == 200


def test_new_admin_must_save_email_and_phone(client):
    admin = _token(client, "admin", "admin123")
    created = client.post(
        "/api/v1/users",
        json={"username": "qtvmoi", "password": "qtv12345", "full_name": "Quản trị mới", "role": "admin"},
        headers={"Authorization": f"Bearer {admin}"},
    )
    assert created.status_code == 201
    fresh = _token(client, "qtvmoi", "qtv12345")
    headers = {"Authorization": f"Bearer {fresh}"}
    blocked = client.get("/api/v1/users", headers=headers)
    assert blocked.status_code == 403
    only_mail = client.patch(
        "/api/v1/auth/me",
        json={"email": "moi@gmail.com"},
        headers=headers,
    )
    assert only_mail.status_code == 400
    saved = client.patch(
        "/api/v1/auth/me",
        json={"email": "moi@gmail.com", "phone": "0987654321"},
        headers=headers,
    )
    assert saved.status_code == 200
    opened = client.get("/api/v1/users", headers=headers)
    assert opened.status_code == 200
