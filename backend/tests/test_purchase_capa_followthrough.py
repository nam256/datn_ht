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
    session_factory = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    with session_factory() as db:
        seed_database(db)

    def override():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", data={"username": username, "password": password})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def material_id(client: TestClient, code: str) -> int:
    rows = client.get("/api/v1/materials", headers=headers(client, "thu_kho", "kho123")).json()
    return next(item["id"] for item in rows if item["code"] == code)


def open_capa(client: TestClient) -> dict:
    rows = client.get(
        "/api/v1/quality/corrective-actions?scope=open",
        headers=headers(client, "lab", "lab123"),
    ).json()
    assert rows, "Chưa có hồ sơ khắc phục"
    return rows[0]


def test_approved_purchase_becomes_a_stock_lot(client: TestClient):
    warehouse = headers(client, "thu_kho", "kho123")
    manager = headers(client, "ql_nm", "ql123")
    created = client.post(
        "/api/v1/stock/purchase-requests",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "requested_qty": 100, "reason": "Tồn thấp"},
    )
    assert created.status_code == 201, created.text
    request_id = created.json()["id"]

    early = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 100, "purchase_request_id": request_id},
    )
    assert early.status_code == 400

    approved = client.post(f"/api/v1/stock/purchase-requests/{request_id}/approve", headers=manager)
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "approved"

    receipt = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": 1, "quantity": 1, "purchase_request_id": request_id, "expiry_date": "2027-12-01"},
    )
    assert receipt.status_code == 201, receipt.text
    lot = receipt.json()
    assert lot["quantity"] == 100
    assert lot["quality_status"] == "quarantine"
    assert lot["ccp1_status"] == "pending"
    assert lot["material_code"] == "NVL-QUE"

    listed = client.get("/api/v1/stock/purchase-requests", headers=warehouse).json()
    saved = next(item for item in listed if item["id"] == request_id)
    assert saved["status"] == "received"
    assert saved["batch_no"] == lot["batch_no"]

    again = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 100, "purchase_request_id": request_id},
    )
    assert again.status_code == 400


def test_investigation_requires_a_cause_and_close_requires_a_result(client: TestClient):
    warehouse = headers(client, "thu_kho", "kho123")
    lab = headers(client, "lab", "lab123")
    receipt = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 20},
    )
    assert receipt.status_code == 201, receipt.text
    failed = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": receipt.json()["id"], "c14": 15},
    )
    assert failed.status_code == 201, failed.text
    capa = open_capa(client)
    missing = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "investigating"},
    )
    assert missing.status_code == 400
    started = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "investigating", "root_cause": "Mẻ đo lệch"},
    )
    assert started.status_code == 200, started.text
    closed = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=headers(client, "attp", "attp123"),
        json={"to_status": "closed", "verification_note": "Xong"},
    )
    assert closed.status_code == 400


def test_retest_and_reject_change_the_lot(client: TestClient):
    warehouse = headers(client, "thu_kho", "kho123")
    lab = headers(client, "lab", "lab123")
    receipt = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 30},
    )
    batch_id = receipt.json()["id"]
    client.post("/api/v1/lab/tests", headers=lab, json={"batch_id": batch_id, "c14": 15})
    capa = open_capa(client)
    client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "investigating", "root_cause": "C14 cao"},
    )
    acted = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "action_pending", "disposition": "retest"},
    )
    assert acted.status_code == 200, acted.text
    assert acted.json()["result_ref"]
    quality = client.get("/api/v1/quality/batches", headers=lab).json()
    lot = next(item for item in quality if item["id"] == batch_id)
    assert lot["quality_status"] == "retest"
    issued = client.post(
        "/api/v1/stock/issues",
        headers=warehouse,
        json={"batch_id": batch_id, "quantity": 1},
    )
    assert issued.status_code == 400

    receipt2 = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 10},
    )
    batch2 = receipt2.json()["id"]
    client.post("/api/v1/lab/tests", headers=lab, json={"batch_id": batch2, "c14": 12})
    capa2 = open_capa(client)
    client.post(
        f"/api/v1/quality/corrective-actions/{capa2['id']}/transition",
        headers=lab,
        json={"to_status": "investigating", "root_cause": "C14 thấp"},
    )
    rejected = client.post(
        f"/api/v1/quality/corrective-actions/{capa2['id']}/transition",
        headers=lab,
        json={"to_status": "action_pending", "disposition": "reject"},
    )
    assert rejected.status_code == 200, rejected.text
    quality = client.get("/api/v1/quality/batches", headers=lab).json()
    lot2 = next(item for item in quality if item["id"] == batch2)
    assert lot2["quality_status"] == "rejected"


def test_use_as_is_releases_without_changing_the_number(client: TestClient):
    warehouse = headers(client, "thu_kho", "kho123")
    lab = headers(client, "lab", "lab123")
    attp = headers(client, "attp", "attp123")
    receipt = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 8},
    )
    batch_id = receipt.json()["id"]
    client.post("/api/v1/lab/tests", headers=lab, json={"batch_id": batch_id, "c14": 15})
    capa = open_capa(client)
    client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "investigating", "root_cause": "Vẫn dùng được"},
    )
    blocked = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "action_pending", "disposition": "use_as_is", "verification_note": "Chấp nhận"},
    )
    assert blocked.status_code == 403
    accepted = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=attp,
        json={"to_status": "action_pending", "disposition": "use_as_is", "verification_note": "Chấp nhận có kiểm soát"},
    )
    assert accepted.status_code == 200, accepted.text
    quality = client.get("/api/v1/quality/batches", headers=attp).json()
    lot = next(item for item in quality if item["id"] == batch_id)
    assert lot["quality_status"] == "released"
    assert lot["ccp1_status"] == "fail"
    assert lot["has_release_certificate"] is True
    certificate = client.get(
        f"/api/v1/quality/batches/{batch_id}/certificate.pdf",
        headers=attp,
    )
    assert certificate.status_code == 200
    assert certificate.content.startswith(b"%PDF")
    again = client.post(f"/api/v1/quality/batches/{batch_id}/sign-release", headers=attp)
    assert again.status_code == 400
    issued = client.post(
        "/api/v1/stock/issues",
        headers=warehouse,
        json={"batch_id": batch_id, "quantity": 1},
    )
    assert issued.status_code == 201, issued.text


def test_rework_creates_a_new_redistill_order(client: TestClient):
    warehouse = headers(client, "thu_kho", "kho123")
    lab = headers(client, "lab", "lab123")
    tech = headers(client, "ky_thuat", "kt123")
    manager = headers(client, "ql_nm", "ql123")
    attp = headers(client, "attp", "attp123")
    oil = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": material_id(client, "NVL-QUE"), "quantity": 40},
    ).json()
    for status in ("sampling", "under_test"):
        assert client.post(
            f"/api/v1/quality/batches/{oil['id']}/transition",
            headers=lab,
            json={"to_status": status},
        ).status_code == 200
    assert client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": oil["id"], "c14": 13.5},
    ).status_code == 201
    assert client.post(
        f"/api/v1/quality/batches/{oil['id']}/transition",
        headers=lab,
        json={"to_status": "awaiting_release"},
    ).status_code == 200
    assert client.post(
        f"/api/v1/quality/batches/{oil['id']}/transition",
        headers=attp,
        json={"to_status": "released", "reason_code": "CCP_PASS", "note": "Đạt"},
    ).status_code == 200
    product = material_id(client, "TP-TCA")
    created = client.post(
        "/api/v1/production/orders",
        headers=tech,
        json={"product_material_id": product, "planned_qty": 20, "order_type": "normal"},
    )
    assert created.status_code == 201, created.text
    order = created.json()
    assert client.post(f"/api/v1/production/orders/{order['id']}/approve", headers=manager).status_code == 200
    assert client.post(
        f"/api/v1/production/orders/{order['id']}/start",
        headers=tech,
        json={"materials": []},
    ).status_code == 200
    assert client.post(
        f"/api/v1/production/orders/{order['id']}/operations",
        headers=tech,
        json={"step": "chung_cat", "t_top": 120, "t_ca_percent": 90},
    ).status_code == 201
    done = client.post(
        f"/api/v1/production/orders/{order['id']}/complete",
        headers=tech,
        json={"actual_qty": 12, "as_finished": False},
    )
    assert done.status_code == 200, done.text
    crude_no = done.json()["output_batch_no"]
    crude = next(item for item in client.get("/api/v1/quality/batches", headers=lab).json() if item["batch_no"] == crude_no)
    assert client.post(
        f"/api/v1/quality/batches/{crude['id']}/transition",
        headers=attp,
        json={"to_status": "released", "reason_code": "HOLD", "note": "Giữ thô"},
    ).status_code == 200
    failed = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": oil["id"], "c14": 15},
    )
    assert failed.status_code == 201, failed.text
    capa = open_capa(client)
    client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "investigating", "root_cause": "Phải cất lại"},
    )
    rework = client.post(
        f"/api/v1/quality/corrective-actions/{capa['id']}/transition",
        headers=lab,
        json={"to_status": "action_pending", "disposition": "rework"},
    )
    assert rework.status_code == 200, rework.text
    orders = client.get("/api/v1/production/orders", headers=tech).json()
    fresh = next(item for item in orders if item["order_no"] == rework.json()["result_ref"])
    assert fresh["order_type"] == "redistill"
    assert fresh["status"] == "draft"
    original = next(item for item in orders if item["id"] == order["id"])
    assert original["status"] == "done"
