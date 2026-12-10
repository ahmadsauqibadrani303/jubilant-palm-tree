from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.hara import HaraArea
from app.models.user import User


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        db.add(
            HaraArea(
                id=1,
                name="Air Hitam Kanan",
                ph_rata2=Decimal("5.02"),
                n_rata2=Decimal("4.57"),
                p_rata2=Decimal("8.63"),
                k_rata2=Decimal("126.83"),
                slope__="41-60",
                texture_of="fine/fine",
            )
        )
        db.add(
            User(
                email="pakar@example.com",
                full_name="Pakar Uji",
                hashed_password=hash_password("expert-password"),
                role="expert",
                is_active=True,
            )
        )
        db.commit()

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def auth_headers(client: TestClient, email: str = "petani@example.com", password: str = "strong-password") -> dict[str, str]:
    if email != "pakar@example.com":
        client.post("/api/v1/auth/register", json={"email": email, "password": password})
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_list_create_update_crop_and_two_way_check(client: TestClient) -> None:
    # 1. List seeded crops (9 standard Indonesian/Bogor crops)
    res_list = client.get("/api/v1/crops")
    assert res_list.status_code == 200
    crops = res_list.json()
    assert len(crops) == 9
    keys = {c["crop_key"] for c in crops}
    assert {"jagung", "kacang_tanah", "kakao", "padi_sawah", "cabai_merah", "ubi_kayu"}.issubset(keys)

    user_headers = auth_headers(client)
    expert_headers = auth_headers(client, email="pakar@example.com", password="expert-password")

    # 2. Regular user CANNOT add or edit Knowledge Base crops (locked to expert/admin)
    res_forbidden_create = client.post(
        "/api/v1/crops",
        json={
            "crop_label": "Tomat",
            "ph_s1_min": 5.5,
            "ph_s1_max": 7.0,
            "n_s1_min": 4.0,
            "p_s1_min": 10.0,
            "k_s1_min": 150.0,
        },
        headers=user_headers,
    )
    assert res_forbidden_create.status_code == 403

    res_forbidden_patch = client.patch(
        "/api/v1/crops/padi_sawah",
        json={"p_s1_min": 8.0},
        headers=user_headers,
    )
    assert res_forbidden_patch.status_code == 403

    # 3. Expert CAN add a new crop (e.g. Tomat) and edit it
    res_create = client.post(
        "/api/v1/crops",
        json={
            "crop_label": "Tomat",
            "ph_s1_min": 5.5,
            "ph_s1_max": 7.0,
            "n_s1_min": 4.0,
            "p_s1_min": 10.0,
            "k_s1_min": 150.0,
            "source_reference": "Balittanah / Djaenudin (2011)",
        },
        headers=expert_headers,
    )
    assert res_create.status_code == 201
    created = res_create.json()
    assert created["crop_key"] == "tomat"

    res_patch = client.patch(
        "/api/v1/crops/tomat",
        json={"p_s1_min": 8.0},
        headers=expert_headers,
    )
    assert res_patch.status_code == 200
    assert res_patch.json()["p_s1_min"] == 8.0

    # 4. Regular user CAN run 2-way interactive check on area 1 without entering nutrients
    res_check = client.post(
        "/api/v1/hara/areas/1/crop-check",
        json={
            "crop_key": "padi_sawah",
            "user_note": "Rencana tanam musim hujan",
        },
        headers=user_headers,
    )
    assert res_check.status_code == 201
    body = res_check.json()
    assert body["crop_key"] == "padi_sawah"
    assert body["suitability_class"] in {"S1", "S2", "S3", "N"}
    assert len(body["nutrient_gaps"]) == 4
    assert "Rencana tanam musim hujan" in body["ai_response"]

    # 5. Check interaction history
    res_hist = client.get("/api/v1/hara/areas/1/crop-checks")
    assert res_hist.status_code == 200
    assert len(res_hist.json()) == 1
