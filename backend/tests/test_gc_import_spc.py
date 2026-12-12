import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import GcImport, LabTest, Material, ProductionOrder, StockBatch, User, Warehouse
from app.seed import seed_database
from app.services.spc import calculate_spc


@pytest.fixture()
def client_and_session():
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
    with TestClient(app) as client:
        yield client, session_factory
    app.dependency_overrides.clear()


def _headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_gc_import_is_atomic_on_invalid_row(client_and_session):
    client, session_factory = client_and_session
    invalid_gc_csv = (
        b"batch_no,analyte,value,unit,tested_at\n"
        b"NVL-UNKNOWN,C14,13.50,%,2026-07-01T08:00:00\n"
        b"NVL-UNKNOWN,C14,not-a-number,%,2026-07-01T08:01:00\n"
    )

    response = client.post(
        "/api/v1/lab/gc-import",
        headers=_headers(client, "lab", "lab123"),
        files={"file": ("gc.csv", invalid_gc_csv, "text/csv")},
    )

    assert response.status_code == 422
    assert response.json()["detail"]["imported"] == 0
    with session_factory() as db:
        assert db.query(LabTest).count() == 0


def test_gc_import_is_idempotent_and_populates_spc(client_and_session):
    client, session_factory = client_and_session
    with session_factory() as db:
        material = db.query(Material).first()
        warehouse = db.query(Warehouse).first()
        db.add(
            StockBatch(
                batch_no="GC-BATCH-001",
                material_id=material.id,
                warehouse_id=warehouse.id,
                quantity=1,
            )
        )
        db.commit()
    content = (Path(__file__).parent / "fixtures" / "gc_sample.csv").read_bytes()
    lab_headers = _headers(client, "lab", "lab123")

    first = client.post(
        "/api/v1/lab/gc-import",
        headers=lab_headers,
        files={"file": ("gc_sample.csv", content, "text/csv")},
    )
    duplicate = client.post(
        "/api/v1/lab/gc-import",
        headers=lab_headers,
        files={"file": ("gc_sample.csv", content, "text/csv")},
    )
    spc = client.get("/api/v1/lab/spc?analyte=C14&limit=100", headers=lab_headers)

    assert first.status_code == 200
    assert first.json()["imported"] == 10
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert spc.status_code == 200
    assert spc.json()["status"] == "ok"
    assert len(spc.json()["points"]) == 10
    with session_factory() as db:
        assert db.query(LabTest).count() == 10
        assert db.query(GcImport).count() == 1


def test_gc_import_keeps_valid_rows_when_another_row_is_invalid(client_and_session):
    client, session_factory = client_and_session
    with session_factory() as db:
        material = db.query(Material).first()
        warehouse = db.query(Warehouse).first()
        db.add(
            StockBatch(
                batch_no="GC-MIX-001",
                material_id=material.id,
                warehouse_id=warehouse.id,
                quantity=1,
            )
        )
        db.commit()
    mixed = (
        b"batch_no,analyte,value,unit,tested_at\n"
        b"GC-MIX-001,C14,13.50,%,2026-07-02T08:00:00\n"
        b"NVL-UNKNOWN,C14,13.50,%,2026-07-02T08:01:00\n"
        b"GC-MIX-001,C14,-1,%,2026-07-02T08:02:00\n"
    )
    response = client.post(
        "/api/v1/lab/gc-import",
        headers=_headers(client, "lab", "lab123"),
        files={"file": ("mixed.csv", mixed, "text/csv")},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["imported"] == 1
    assert len(body["errors"]) == 2
    with session_factory() as db:
        tests = db.query(LabTest).all()
        assert len(tests) == 1
        assert float(tests[0].c14) == 13.5
        assert tests[0].result_status.value == "pass"


def test_spc_flags_value_above_ucl():
    values = [10.0, 10.1, 9.9, 10.0, 10.2, 9.8, 10.1, 9.9, 10.0, 20.0]

    result = calculate_spc(values)

    assert result.status == "ok"
    assert result.points[-1].out_of_control is True
    assert result.points[-1].value > result.ucl


def test_manual_lab_rejects_blank_both_and_negative_but_keeps_out_of_range(client_and_session):
    client, session_factory = client_and_session
    lab = _headers(client, "lab", "lab123")
    warehouse = _headers(client, "thu_kho", "kho123")
    materials = client.get("/api/v1/materials", headers=warehouse).json()
    raw = next(item for item in materials if item["code"] == "NVL-QUE")
    batch = client.post(
        "/api/v1/stock/receipts",
        headers=warehouse,
        json={"material_id": raw["id"], "warehouse_id": 1, "quantity": 10, "ccp1_c14": 13.5},
    ).json()
    batch_id = batch["id"]

    empty = client.post("/api/v1/lab/tests", headers=lab, json={"batch_id": batch_id})
    both = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch_id, "c14": 13.5, "t_ca_percent": 99.5},
    )
    negative = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch_id, "c14": -1},
    )
    low = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch_id, "c14": 10},
    )

    assert empty.status_code == 400
    assert both.status_code == 400
    assert "một chỉ tiêu" in both.json()["detail"]
    assert negative.status_code == 400
    assert low.status_code == 201
    assert low.json()["result_status"] == "fail"
    with session_factory() as db:
        assert db.query(LabTest).count() == 1


def test_manual_tca_passes_above_99_without_top_temperature(client_and_session):
    client, session_factory = client_and_session
    with session_factory() as db:
        user = db.query(User).filter(User.username == "lab").one()
        product = db.query(Material).filter(Material.code == "TP-TCA").one()
        warehouse = db.query(Warehouse).first()
        batch = StockBatch(
            batch_no="TP-LAB-001",
            material_id=product.id,
            warehouse_id=warehouse.id,
            quantity=1,
        )
        order = ProductionOrder(
            order_no="MO-LAB-001",
            product_material_id=product.id,
            planned_qty=10,
            created_by_id=user.id,
        )
        db.add(batch)
        db.add(order)
        db.commit()
        batch_id = batch.id
        order_id = order.id

    lab = _headers(client, "lab", "lab123")
    wrong = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch_id, "c14": 13.5},
    )
    passed = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"batch_id": batch_id, "t_ca_percent": 99.5},
    )
    failed = client.post(
        "/api/v1/lab/tests",
        headers=lab,
        json={"order_id": order_id, "t_ca_percent": 99},
    )

    assert wrong.status_code == 400
    assert passed.status_code == 201
    assert passed.json()["result_status"] == "pass"
    assert passed.json()["test_type"] == "tCA"
    assert failed.status_code == 201
    assert failed.json()["result_status"] == "fail"


def test_spc_requires_ten_points():
    result = calculate_spc([10.0] * 9)

    assert result.status == "insufficient_data"
    assert len(result.points) == 9


def test_sample_workbook_imports_and_spc_changes_by_case(client_and_session):
    client, session_factory = client_and_session
    sample = (
        Path(__file__).resolve().parents[2]
        / "frontend"
        / "public"
        / "samples"
        / "gc-giam-sat-mau.xlsx"
    )
    content = sample.read_bytes()
    lab_headers = _headers(client, "lab", "lab123")

    created = client.post(
        "/api/v1/lab/gc-import",
        headers=lab_headers,
        files={
            "file": (
                "gc-giam-sat-mau.xlsx",
                content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    again = client.post(
        "/api/v1/lab/gc-import",
        headers=lab_headers,
        files={
            "file": (
                "gc-giam-sat-mau.xlsx",
                content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    c14 = client.get("/api/v1/lab/spc?analyte=C14&limit=200", headers=lab_headers)
    t_ca = client.get("/api/v1/lab/spc?analyte=tCA&limit=200", headers=lab_headers)

    assert created.status_code == 200, created.text
    assert created.json()["imported"] == 120
    assert again.status_code == 200
    assert again.json()["duplicate"] is True
    assert c14.status_code == 200
    assert t_ca.status_code == 200

    def grouped(payload: dict) -> dict[str, list[float]]:
        buckets: dict[str, list[float]] = {}
        for point in payload["points"]:
            buckets.setdefault(point["case"], []).append(point["value"])
        return buckets

    c14_cases = grouped(c14.json())
    t_ca_cases = grouped(t_ca.json())
    assert set(c14_cases) == {"1", "2", "3", "4", "5"}
    assert set(t_ca_cases) == {"1", "2", "3", "4", "5"}
    assert all(len(values) == 12 for values in c14_cases.values())
    outlier = next(point for point in c14.json()["points"] if point["case"] == "4" and point["value"] == 14.15)
    assert outlier["source_line"] == 96
    assert outlier["product"] == "Tinh dầu quế (NVL-QUE)"

    overall = calculate_spc([point["value"] for point in c14.json()["points"]])
    stable = calculate_spc(c14_cases["1"])
    near = calculate_spc(c14_cases["3"])
    above = calculate_spc(c14_cases["4"])
    below = calculate_spc(c14_cases["5"])

    assert overall.status == "ok"
    assert any(point.out_of_control for point in overall.points)
    assert all(not point.out_of_control for point in stable.points)
    assert all(not point.out_of_control for point in near.points)
    assert above.points[-1].out_of_control is True
    assert above.points[-1].value > above.ucl
    assert below.points[-1].out_of_control is True
    assert below.points[-1].value < below.lcl
    assert calculate_spc(t_ca_cases["4"]).points[-1].value > calculate_spc(t_ca_cases["4"]).ucl
    assert calculate_spc(t_ca_cases["5"]).points[-1].value < calculate_spc(t_ca_cases["5"]).lcl

    with session_factory() as db:
        batch = db.query(StockBatch).filter(StockBatch.batch_no == "NVL-GC-001").one()
        assert float(batch.quantity) == 0
        assert db.query(LabTest).count() == 120
