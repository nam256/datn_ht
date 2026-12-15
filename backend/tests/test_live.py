import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import UserRole
from app.seed import seed_database
from app.services import live


@pytest.fixture()
def env():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    with Session() as db:
        seed_database(db)

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_publish_skips_warehouse_on_quality_signal():
    live.reset()
    live.bind_loop(None)
    warehouse_id, warehouse_queue = live.subscribe(UserRole.thu_kho)
    lab_id, lab_queue = live.subscribe(UserRole.lab)
    try:
        live.publish("quality", "/quality")
        assert warehouse_queue.empty()
        item = lab_queue.get_nowait()
        assert item["kind"] == "quality"
        assert item["href"] == "/quality"
        assert set(item) == {"kind", "href", "at"}
    finally:
        live.unsubscribe(warehouse_id)
        live.unsubscribe(lab_id)
    assert live.connection_count() == 0


def test_queue_drops_oldest_when_full():
    live.reset()
    live.bind_loop(None)
    connection_id, queue = live.subscribe(UserRole.lab)
    try:
        for index in range(25):
            live.publish(f"n{index}", "/quality")
        assert queue.qsize() == 20
        first = queue.get_nowait()
        assert first["kind"] == "n5"
    finally:
        live.unsubscribe(connection_id)


def test_stream_requires_token(env):
    response = env.get("/api/v1/dashboard/stream")
    assert response.status_code == 401


def test_stream_opens_and_closes(env):
    client = env
    login = client.post("/api/v1/auth/login", data={"username": "lab", "password": "lab123"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    before = live.connection_count()
    with client.stream(
        "GET",
        "/api/v1/dashboard/stream",
        headers={"Authorization": f"Bearer {token}"},
    ) as response:
        assert response.status_code == 200
        assert live.connection_count() == before + 1
    assert live.connection_count() == before
