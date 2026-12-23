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


def test_create_sheet():
    response = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    )
    assert response.status_code == 200
    assert "id" in response.json()


def test_create_sheet_duplicate_names():
    response = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "supino", "sets": 4, "reps": 12, "rest_seconds": 60},
                {"name": "Supino", "sets": 3, "reps": 10, "rest_seconds": 60},
            ],
        },
    )
    assert response.status_code == 422


def test_get_sheet():
    created = client.post(
        "/sheets",
        json={
            "name": "Costas",
            "exercises": [
                {"name": "Remada", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()

    response = client.get(f"/sheets/{created['id']}")

    assert response.status_code == 200
    assert response.json()["name"] == "Costas"


def test_get_sheet_not_found():
    response = client.get("/sheets/id-inexistente")
    assert response.status_code == 404


def test_list_sheets():
    client.post(
        "/sheets",
        json={
            "name": "Ficha da lista",
            "exercises": [
                {"name": "Agachamento", "sets": 4, "reps": 10, "rest_seconds": 90},
            ],
        },
    )

    response = client.get("/sheets")

    assert response.status_code == 200
    names = [item["name"] for item in response.json()]
    assert "Ficha da lista" in names


def test_first_sheet_gets_id():
    response = client.post(
        "/sheets",
        json={
            "name": "Ombro",
            "exercises": [
                {"name": "Elevacao lateral", "sets": 3, "reps": 12, "rest_seconds": 45},
            ],
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["id"], str)
    assert len(response.json()["id"]) > 0


def test_delete_sheet():
    created = client.post(
        "/sheets",
        json={
            "name": "Biceps",
            "exercises": [
                {"name": "Rosca direta", "sets": 3, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()

    response = client.delete(f"/sheets/{created['id']}")
    assert response.status_code == 204

    response = client.get(f"/sheets/{created['id']}")
    assert response.status_code == 404


def test_delete_sheet_not_found():
    response = client.delete("/sheets/id-inexistente")
    assert response.status_code == 404


def test_update_sheet():
    created = client.post(
        "/sheets",
        json={
            "name": "Ombro",
            "exercises": [
                {"name": "Desenvolvimento", "sets": 4, "reps": 10, "rest_seconds": 60},
            ],
        },
    ).json()
    response = client.put(
        f"/sheets/{created['id']}",
        json={
            "name": "Ombro e trapezio",
            "exercises": [
                {"name": "Desenvolvimento", "sets": 4, "reps": 10, "rest_seconds": 60},
                {"name": "Encolhimento", "sets": 3, "reps": 12, "rest_seconds": 60},
            ],
        },
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Ombro e trapezio"
    assert len(response.json()["exercises"]) == 2


def test_update_sheet_not_found():
    response = client.put(
        "/sheets/id-inexistente",
        json={
            "name": "Qualquer",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    )
    assert response.status_code == 404


def test_add_exercise():
    created = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()

    response = client.post(
        f"/sheets/{created['id']}/exercises",
        json={"name": "Crucifixo", "sets": 3, "reps": 12, "rest_seconds": 60},
    )
    assert response.status_code == 200
    assert len(response.json()["exercises"]) == 2


def test_add_exercise_duplicate_name():
    created = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()
    response = client.post(
        f"/sheets/{created['id']}/exercises",
        json={"name": "supino", "sets": 3, "reps": 10, "rest_seconds": 60},
    )
    assert response.status_code == 409


def test_add_exercise_sheet_not_found():
    response = client.post(
        "/sheets/id-inexistente/exercises",
        json={"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
    )
    assert response.status_code == 404


def test_sheets_unauthenticated():
    app.dependency_overrides.clear()
    response = client.get("/sheets")
    assert response.status_code in (401, 403)


def test_user_cannot_access_other_users_sheet():
    created = client.post(
        "/sheets",
        json={
            "name": "Treino do A",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()

    app.dependency_overrides[get_current_user] = lambda: "user-b"

    assert client.get("/sheets").json() == []
    assert client.get(f"/sheets/{created['id']}").status_code == 404
    assert client.delete(f"/sheets/{created['id']}").status_code == 404
    assert (
        client.put(
            f"/sheets/{created['id']}",
            json={
                "name": "Hacked",
                "exercises": [
                    {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
                ],
            },
        ).status_code
        == 404
    )


def test_update_exercise_weight():
    created = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {
                    "name": "Supino",
                    "sets": 4,
                    "reps": 12,
                    "weight_kg": 40.0,
                    "rest_seconds": 60,
                },
            ],
        },
    ).json()

    response = client.patch(
        f"/sheets/{created['id']}/exercises/weight",
        json={"exercise_name": "Supino", "new_weight_kg": 50.0},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["sheet_id"] == created["id"]
    assert body["exercise_name"] == "Supino"
    assert body["old_weight_kg"] == 40.0
    assert body["new_weight_kg"] == 50.0
    assert "40.0kg para 50.0kg" in body["message"]

    # Confirma que o novo peso ficou salvo no banco
    updated_sheet = client.get(f"/sheets/{created['id']}").json()
    assert updated_sheet["exercises"][0]["weight_kg"] == 50.0


def test_update_exercise_weight_case_insensitive():
    created = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {
                    "name": "Supino reto",
                    "sets": 4,
                    "reps": 10,
                    "weight_kg": 30.0,
                    "rest_seconds": 60,
                },
            ],
        },
    ).json()

    response = client.patch(
        f"/sheets/{created['id']}/exercises/weight",
        json={"exercise_name": "  supino RETO  ", "new_weight_kg": 35.0},
    )

    assert response.status_code == 200, response.json()
    assert response.json()["new_weight_kg"] == 35.0


def test_update_exercise_weight_exercise_not_found():
    created = client.post(
        "/sheets",
        json={
            "name": "Peito",
            "exercises": [
                {"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60},
            ],
        },
    ).json()

    response = client.patch(
        f"/sheets/{created['id']}/exercises/weight",
        json={"exercise_name": "Agachamento", "new_weight_kg": 80.0},
    )

    assert response.status_code == 404


def test_update_exercise_weight_sheet_not_found():
    response = client.patch(
        "/sheets/id-inexistente/exercises/weight",
        json={"exercise_name": "Supino", "new_weight_kg": 50.0},
    )
    assert response.status_code == 404


def test_user_cannot_update_other_users_exercise_weight():
    created = client.post(
        "/sheets",
        json={
            "name": "Treino do A",
            "exercises": [
                {
                    "name": "Supino",
                    "sets": 4,
                    "reps": 12,
                    "weight_kg": 40.0,
                    "rest_seconds": 60,
                },
            ],
        },
    ).json()

    app.dependency_overrides[get_current_user] = lambda: "user-b"

    response = client.patch(
        f"/sheets/{created['id']}/exercises/weight",
        json={"exercise_name": "Supino", "new_weight_kg": 100.0},
    )
    assert response.status_code == 404