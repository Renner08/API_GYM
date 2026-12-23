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


def create_sheet():
    return client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()


def test_create_log():
    sheet = create_sheet()
    response = client.post(
        "/logs",
        json={
            "sheet_id": sheet["id"],
            "performed_at": "2026-11-28T10:30:00",
            "notes": "Treino pesado",
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["id"], str)
    assert len(response.json()["id"]) > 0


def test_create_log_sheet_not_found():
    response = client.post(
        "/logs",
        json={"sheet_id": "id-inexistente", "performed_at": "2026-11-28T10:30:00"},
    )
    assert response.status_code == 404


def test_list_logs():
    sheet = create_sheet()
    client.post(
        "/logs",
        json={"sheet_id": sheet["id"], "performed_at": "2026-11-28T10:30:00"},
    )
    response = client.get("/logs")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_logs_unauthenticated():
    app.dependency_overrides.clear()
    response = client.get("/logs")
    assert response.status_code in (401, 403)


def test_user_cannot_create_or_see_other_users_logs():
    sheet = create_sheet()
    client.post(
        "/logs",
        json={"sheet_id": sheet["id"], "performed_at": "2026-11-28T10:30:00"},
    )

    app.dependency_overrides[get_current_user] = lambda: "user-b"

    assert client.get("/logs").json() == []
    assert (
        client.post(
            "/logs",
            json={"sheet_id": sheet["id"], "performed_at": "2026-11-28T10:30:00"},
        ).status_code
        == 404
    )