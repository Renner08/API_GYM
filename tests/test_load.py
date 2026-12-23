import pytest
from fastapi.testclient import TestClient

from auth import get_current_user
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown():
    app.dependency_overrides[get_current_user] = lambda: "user-a"
    yield
    app.dependency_overrides.clear()


def test_create_load():
    response = client.post(
        "/loads",
        json={
            "exercise_name": "Supino",
            "weight_kg": 80.5,
            "recorded_at": "2026-11-28T10:30:00",
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["id"], str)
    assert len(response.json()["id"]) > 0
    assert response.json()["weight_kg"] == 80.5


def test_create_load_negative_weight():
    response = client.post(
        "/loads",
        json={
            "exercise_name": "Supino",
            "weight_kg": -5,
            "recorded_at": "2026-11-28T10:30:00",
        },
    )
    assert response.status_code == 422


def test_list_loads():
    client.post(
        "/loads",
        json={
            "exercise_name": "Agachamento",
            "weight_kg": 100,
            "recorded_at": "2026-11-28T10:30:00",
        },
    )
    response = client.get("/loads")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_loads_unauthenticated():
    app.dependency_overrides.clear()
    response = client.get("/loads")
    assert response.status_code in (401, 403)


def test_user_cannot_see_other_users_loads():
    client.post(
        "/loads",
        json={
            "exercise_name": "Supino",
            "weight_kg": 80.5,
            "recorded_at": "2026-11-28T10:30:00",
        },
    )

    app.dependency_overrides[get_current_user] = lambda: "user-b"

    response = client.get("/loads")
    assert response.status_code == 200
    assert response.json() == []