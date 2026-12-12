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


def material(client: TestClient, code: str) -> dict:
    rows = client.get("/api/v1/materials", headers=headers(client, "thu_kho", "kho123")).json()
    return next(item for item in rows if item["code"] == code)


def release_cinnamon(client: TestClient, quantity: float = 100) -> dict:
    warehouse = headers(client, "thu_kho", "kho123")
    raw = material(client, "NVL-QUE")
    receipt = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": raw["id"], "warehouse_id": 1, "quantity": quantity, "ccp1_c14": 13.5},
    )
    assert receipt.status_code == 201
    batch = receipt.json()
    lab = headers(client, "lab", "lab123")
    for status in ("sampling", "under_test"):
        step = client.post(
            f"/api/v1/quality/batches/{batch['id']}/transition",
            headers=lab,
            json={"to_status": status, "reason_code": "LAB_PROCESS"},
        )
        assert step.status_code == 200
    tested = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch["id"], "test_type": "C14", "c14": 13.5},
    )
    assert tested.status_code == 201
    awaiting = client.post(
        f"/api/v1/quality/batches/{batch['id']}/transition",
        headers=lab,
        json={"to_status": "awaiting_release", "reason_code": "CCP_PASS"},
    )
    assert awaiting.status_code == 200
    released = client.post(
        f"/api/v1/quality/batches/{batch['id']}/transition",
        headers=headers(client, "attp", "attp123"),
        json={"to_status": "released", "reason_code": "CCP_PASS", "note": "Đạt"},
    )
    assert released.status_code == 200
    return batch


def release_batch(client: TestClient, batch_id: int) -> None:
    released = client.post(
        f"/api/v1/quality/batches/{batch_id}/transition",
        headers=headers(client, "attp", "attp123"),
        json={"to_status": "released", "reason_code": "CCP_PASS", "note": "Đạt"},
    )
    assert released.status_code == 200


def run_order(client: TestClient, *, order_type: str, planned: float, t_top: float, t_ca: float) -> dict:
    tech = headers(client, "ky_thuat", "kt123")
    product = material(client, "TP-TCA")
    created = client.post(
        "/api/v1/production/orders",
        headers=tech,
        json={"product_material_id": product["id"], "planned_qty": planned, "order_type": order_type},
    )
    assert created.status_code == 201, created.text
    order = created.json()
    approved = client.post(
        f"/api/v1/production/orders/{order['id']}/approve",
        headers=headers(client, "ql_nm", "ql123"),
    )
    assert approved.status_code == 200, approved.text
    started = client.post(
        f"/api/v1/production/orders/{order['id']}/start",
        headers=tech,
        json={"materials": []},
    )
    assert started.status_code == 200, started.text
    recorded = client.post(
        f"/api/v1/production/orders/{order['id']}/operations",
        headers=tech,
        json={"step": "chung_cat", "t_top": t_top, "t_ca_percent": t_ca},
    )
    assert recorded.status_code == 201, recorded.text
    return order


def batches_by_no(client: TestClient) -> dict[str, dict]:
    rows = client.get("/api/v1/stock/batches", headers=headers(client, "ky_thuat", "kt123")).json()
    return {row["batch_no"]: row for row in rows}


def reserved_codes(client: TestClient, order_id: int) -> set[str]:
    reservations = client.get(
        f"/api/v1/production/orders/{order_id}/reservations",
        headers=headers(client, "ql_nm", "ql123"),
    ).json()
    stock = batches_by_no(client)
    return {stock[item["batch_no"]]["material_code"] for item in reservations}


def test_actual_qty_cannot_exceed_issued_input(client: TestClient):
    release_cinnamon(client)
    order = run_order(client, order_type="normal", planned=40, t_top=108, t_ca=99.5)
    done = client.post(
        f"/api/v1/production/orders/{order['id']}/complete",
        headers=headers(client, "ky_thuat", "kt123"),
        json={"actual_qty": 41, "as_finished": True},
    )
    assert done.status_code == 400
    assert "không được lớn hơn" in done.json()["detail"]


def test_finished_batch_creates_tp_only(client: TestClient):
    release_cinnamon(client)
    order = run_order(client, order_type="normal", planned=40, t_top=108, t_ca=99.5)
    done = client.post(
        f"/api/v1/production/orders/{order['id']}/complete",
        headers=headers(client, "ky_thuat", "kt123"),
        json={"actual_qty": 30, "as_finished": True},
    )
    assert done.status_code == 200, done.text
    output = batches_by_no(client)[done.json()["output_batch_no"]]
    assert output["batch_no"].startswith("TP-")
    assert output["material_code"] == "TP-TCA"
    assert output["quality_status"] == "awaiting_release"
    assert output["ccp1_status"] == "pass"
    assert not any(row["material_code"] == "BTP-THO" for row in batches_by_no(client).values())


def test_failed_ccp2_cannot_close_as_finished_product(client: TestClient):
    release_cinnamon(client)
    order = run_order(client, order_type="normal", planned=40, t_top=120, t_ca=90)
    done = client.post(
        f"/api/v1/production/orders/{order['id']}/complete",
        headers=headers(client, "ky_thuat", "kt123"),
        json={"actual_qty": 20, "as_finished": True},
    )
    assert done.status_code == 400


def test_failed_ccp2_keeps_crude_batch(client: TestClient):
    release_cinnamon(client)
    order = run_order(client, order_type="normal", planned=40, t_top=120, t_ca=90)
    done = client.post(
        f"/api/v1/production/orders/{order['id']}/complete",
        headers=headers(client, "ky_thuat", "kt123"),
        json={"actual_qty": 18, "as_finished": False},
    )
    assert done.status_code == 200, done.text
    output = batches_by_no(client)[done.json()["output_batch_no"]]
    assert output["batch_no"].startswith("BTP-")
    assert output["material_code"] == "BTP-THO"
    assert output["quality_status"] == "awaiting_release"
    assert output["quantity"] == 18


def test_normal_approval_reserves_cinnamon_only(client: TestClient):
    release_cinnamon(client)
    tech = headers(client, "ky_thuat", "kt123")
    product = material(client, "TP-TCA")
    created = client.post(
        "/api/v1/production/orders",
        headers=tech,
        json={"product_material_id": product["id"], "planned_qty": 25, "order_type": "normal"},
    )
    assert created.status_code == 201
    approved = client.post(
        f"/api/v1/production/orders/{created.json()['id']}/approve",
        headers=headers(client, "ql_nm", "ql123"),
    )
    assert approved.status_code == 200, approved.text
    assert reserved_codes(client, created.json()["id"]) == {"NVL-QUE"}


def test_redistill_reserves_released_crude_only(client: TestClient):
    release_cinnamon(client)
    crude_order = run_order(client, order_type="normal", planned=30, t_top=120, t_ca=90)
    kept = client.post(
        f"/api/v1/production/orders/{crude_order['id']}/complete",
        headers=headers(client, "ky_thuat", "kt123"),
        json={"actual_qty": 20, "as_finished": False},
    )
    assert kept.status_code == 200, kept.text
    crude = batches_by_no(client)[kept.json()["output_batch_no"]]
    blocked = client.post(
        "/api/v1/production/orders",
        headers=headers(client, "ky_thuat", "kt123"),
        json={
            "product_material_id": material(client, "TP-TCA")["id"],
            "planned_qty": 10,
            "order_type": "redistill",
        },
    )
    assert blocked.status_code == 201
    not_released = client.post(
        f"/api/v1/production/orders/{blocked.json()['id']}/approve",
        headers=headers(client, "ql_nm", "ql123"),
    )
    assert not_released.status_code == 400
    assert "BTP-THO" in not_released.json()["detail"]

    release_batch(client, crude["id"])
    created = client.post(
        "/api/v1/production/orders",
        headers=headers(client, "ky_thuat", "kt123"),
        json={
            "product_material_id": material(client, "TP-TCA")["id"],
            "planned_qty": 10,
            "order_type": "redistill",
        },
    )
    assert created.status_code == 201
    approved = client.post(
        f"/api/v1/production/orders/{created.json()['id']}/approve",
        headers=headers(client, "ql_nm", "ql123"),
    )
    assert approved.status_code == 200, approved.text
    assert reserved_codes(client, created.json()["id"]) == {"BTP-THO"}

    short = client.post(
        "/api/v1/production/orders",
        headers=headers(client, "ky_thuat", "kt123"),
        json={
            "product_material_id": material(client, "TP-TCA")["id"],
            "planned_qty": 100,
            "order_type": "redistill",
        },
    )
    assert short.status_code == 201
    lacking = client.post(
        f"/api/v1/production/orders/{short.json()['id']}/approve",
        headers=headers(client, "ql_nm", "ql123"),
    )
    assert lacking.status_code == 400
    assert "BTP-THO" in lacking.json()["detail"]
