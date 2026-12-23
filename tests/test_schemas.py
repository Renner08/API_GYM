import pytest
from pydantic import ValidationError

from schemas import ExerciseCreate, LoadProgressCreate, WorkoutLogCreate, WorkoutSheetCreate


# ---------- ExerciseCreate ----------


def test_exercise():
    ex = ExerciseCreate(name="supino reto", sets=2, reps=10, rest_seconds=120)
    assert ex.name == "Supino reto"


def test_nome_muito_longo():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="a" * 26, sets=3, reps=10, rest_seconds=60)


def test_nome_no_limite_aceito():
    ex = ExerciseCreate(name="a" * 25, sets=3, reps=10, rest_seconds=60)
    assert len(ex.name) == 25


def test_name_invalido():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="", sets=3, reps=6, rest_seconds=60)


def test_name_is_capitalized():
    ex = ExerciseCreate(name="  leg PRESS ", sets=3, reps=10, rest_seconds=60)
    assert ex.name == "Leg press"


def test_name_only_spaces_rejected():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="   ", sets=3, reps=10, rest_seconds=60)


def test_name_not_string_rejected():
    with pytest.raises(ValidationError):
        ExerciseCreate(name=123, sets=3, reps=10, rest_seconds=60)


def test_sets_zero_rejeitado():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="leg press", sets=0, reps=5, rest_seconds=60)


def test_reps_zero():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="supino", sets=3, reps=0, rest_seconds=30)


def test_rest_seconds_limite():
    with pytest.raises(ValidationError):
        ExerciseCreate(name="flexora", sets=3, reps=20, rest_seconds=301)


def test_rest_seconds_no_limite_aceito():
    ex = ExerciseCreate(name="flexora", sets=3, reps=20, rest_seconds=300)
    assert ex.rest_seconds == 300


def test_rest_seconds_zero_aceito():
    ex = ExerciseCreate(name="supino inclinado", sets=2, reps=10, rest_seconds=0)
    assert ex.rest_seconds == 0


# ---------- WorkoutSheetCreate ----------


def test_um_exercicio_no_treino():
    sheet = WorkoutSheetCreate(
        name="Peito e tríceps",
        exercises=[{"name": "Supino", "sets": 4, "reps": 12, "rest_seconds": 60}],
)
    assert len(sheet.exercises) == 1


def test_sets_dentro_da_lista():
    with pytest.raises(ValidationError):
        WorkoutSheetCreate(
            name="perna",
            exercises=[{"name": "leg press", "sets": 0, "reps": 12, "rest_seconds": 60}],
)


def test_exercises_vazio():
    with pytest.raises(ValidationError):
        WorkoutSheetCreate(
            name="costas e biceps",
            exercises=[],
)


def test_duplicate_exercise_names_rejected():
    with pytest.raises(ValidationError):
        WorkoutSheetCreate(
            name="Peito",
            exercises=[
                {"name": "supino", "sets": 4, "reps": 12, "rest_seconds": 60},
                {"name": "Supino", "sets": 3, "reps": 10, "rest_seconds": 60},
            ],
)


# ---------- WorkoutLogCreate ----------


def test_log_sem_notes():
    log = WorkoutLogCreate(
        sheet_id="sheet-1",
        performed_at="2026-11-04T10:30:00",
)
    assert log.notes is None


def test_log_with_notes():
    log = WorkoutLogCreate(
        sheet_id="sheet-1",
        performed_at="2026-11-04T10:30:00",
        notes="teste de notas",
)
    assert log.notes == "teste de notas"


def test_sheet_id_rejeitado():
    with pytest.raises(ValidationError):
        WorkoutLogCreate(
            sheet_id="",
            performed_at="2026-11-04T10:30:00",
)


# ---------- LoadProgressCreate ----------


def test_peso_zero_aceito():
    load = LoadProgressCreate(
        exercise_name="supino",
        weight_kg=0,
        recorded_at="2026-11-04T10:30:00",
)
    assert load.weight_kg == 0


def test_peso_no_limite_aceito():
    load = LoadProgressCreate(
        exercise_name="agachamento",
        weight_kg=1000,
        recorded_at="2026-11-04T10:30:00",
)
    assert load.weight_kg == 1000


def test_peso_negativo_rejeitado():
    with pytest.raises(ValidationError):
        LoadProgressCreate(
            exercise_name="leg press",
            weight_kg=-5,
            recorded_at="2026-11-04T10:30:00",
)


def test_peso_acima_limite():
    with pytest.raises(ValidationError):
        LoadProgressCreate(
            exercise_name="elevação lateral",
            weight_kg=1001,
            recorded_at="2026-11-04T10:30:00",

)