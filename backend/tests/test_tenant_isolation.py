import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.seed import seed

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def client():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed(db)
    db.close()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def _login(c: TestClient, email: str, password: str, slug: str | None = None) -> dict:
    body = {"email": email, "password": password}
    if slug:
        body["tenant_slug"] = slug
    r = c.post("/api/v1/auth/login-json", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def test_tenant_isolation_clients(client: TestClient):
    t1 = _login(client, "owner@angelbeauty.kz", "owner123")
    t2 = _login(client, "demo@demo.kz", "demo123")

    r1 = client.get("/api/v1/clients", headers={"Authorization": f"Bearer {t1['access_token']}"})
    r2 = client.get("/api/v1/clients", headers={"Authorization": f"Bearer {t2['access_token']}"})
    assert r1.status_code == 200 and r2.status_code == 200
    ids1 = {x["phone"] for x in r1.json()["items"]}
    ids2 = {x["phone"] for x in r2.json()["items"]}
    assert ids1.isdisjoint(ids2)


def test_free_plan_blocks_third_master(client: TestClient):
    tok = _login(client, "demo@demo.kz", "demo123")
    headers = {"Authorization": f"Bearer {tok['access_token']}"}
    payload = {
        "email": "newmaster@demo.kz",
        "password": "master123",
        "full_name": "New Master",
        "service_ids": [],
        "schedules": [],
    }
    r = client.post("/api/v1/staff", json=payload, headers=headers)
    assert r.status_code == 402
    assert r.json()["detail"]["code"] == "TENANT_LIMIT_EXCEEDED"


def test_upgrade_unblocks_master(client: TestClient):
    tok = _login(client, "demo@demo.kz", "demo123")
    headers = {"Authorization": f"Bearer {tok['access_token']}"}
    client.post("/api/v1/billing/upgrade", json={"plan_code": "pro"}, headers=headers)
    payload = {
        "email": "newmaster@demo.kz",
        "password": "master123",
        "full_name": "New Master",
        "service_ids": [],
        "schedules": [],
    }
    r = client.post("/api/v1/staff", json=payload, headers=headers)
    assert r.status_code == 200


def test_signup_creates_tenant(client: TestClient):
    r = client.post(
        "/api/v1/signup",
        json={
            "salon_name": "New Salon",
            "slug": "new-salon-test",
            "owner_email": "newowner@test.kz",
            "owner_password": "test1234",
            "owner_name": "New Owner",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["tenant_slug"] == "new-salon-test"
