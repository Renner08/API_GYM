from decimal import Decimal
from uuid import uuid4

from boto3.dynamodb.conditions import Key
from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from database import table
from schemas import ExerciseCreate, ExerciseWeightUpdateResponse, WorkoutSheetCreate, WorkoutSheetResponse, weightuptade

sheet_router = APIRouter(prefix="/sheets", tags=["sheets"])


def _exercises_to_dynamo(exercises: list) -> list[dict]:
    result = []
    for ex in exercises:
        data = ex.model_dump() if hasattr(ex, "model_dump") else dict(ex)
        data["weight_kg"] = Decimal(str(data.get("weight_kg", 0.0)))
        result.append(data)
    return result


def _find_exercise(exercises, exercise_name: str):
    normalized = exercise_name.strip().lower()
    for ex in exercises:
        if ex.name.strip().lower() == normalized:
            return ex
    return None


def _get_user_sheet(sheet_id: str, user_id: str) -> WorkoutSheetResponse:
    response = table.get_item(
        Key={
            "pk": f"USER#{user_id}",
            "sk": f"SHEET#{sheet_id}"})
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="sheet not found")
    return WorkoutSheetResponse(**item)


@sheet_router.post("", response_model=WorkoutSheetResponse)
def create_sheet(sheet: WorkoutSheetCreate, user_id: str = Depends(get_current_user)):
    sheet_id = str(uuid4())
    item = {
        "pk": f"USER#{user_id}",
        "sk": f"SHEET#{sheet_id}",
        "id": sheet_id,
        "name": sheet.name,
        "exercises": _exercises_to_dynamo(sheet.exercises)}
    table.put_item(Item=item)
    return WorkoutSheetResponse(id=sheet_id, **sheet.model_dump())


@sheet_router.get("", response_model=list[WorkoutSheetResponse])
def list_sheets(user_id: str = Depends(get_current_user)):
    response = table.query(
        KeyConditionExpression=(
            Key("pk").eq(f"USER#{user_id}") & Key("sk").begins_with("SHEET#")))
    return [WorkoutSheetResponse(**item) for item in response.get("Items", [])]


@sheet_router.get("/{sheet_id}", response_model=WorkoutSheetResponse)
def get_sheet(sheet_id: str, user_id: str = Depends(get_current_user)):
    return _get_user_sheet(sheet_id, user_id)


@sheet_router.delete("/{sheet_id}", status_code=204)
def delete_sheet(sheet_id: str, user_id: str = Depends(get_current_user)):
    _get_user_sheet(sheet_id, user_id)
    table.delete_item(
        Key={
            "pk": f"USER#{user_id}",
            "sk": f"SHEET#{sheet_id}"})


@sheet_router.put("/{sheet_id}", response_model=WorkoutSheetResponse)
def update_sheet(
    sheet_id: str,
    sheet: WorkoutSheetCreate,
    user_id: str = Depends(get_current_user)):
    _get_user_sheet(sheet_id, user_id)
    item = {
        "pk": f"USER#{user_id}",
        "sk": f"SHEET#{sheet_id}",
        "id": sheet_id,
        "name": sheet.name,
        "exercises": _exercises_to_dynamo(sheet.exercises),
    }
    table.put_item(Item=item)
    return WorkoutSheetResponse(id=sheet_id, **sheet.model_dump())


@sheet_router.post("/{sheet_id}/exercises", response_model=WorkoutSheetResponse)
def add_exercise(
    sheet_id: str,
    exercise: ExerciseCreate,
    user_id: str = Depends(get_current_user)):
    sheet = _get_user_sheet(sheet_id, user_id)
    names = [ex.name for ex in sheet.exercises]
    if exercise.name in names:
        raise HTTPException(
            status_code=409, detail="this exercise is already in the sheet")
    sheet.exercises.append(exercise)
    item = {
        "pk": f"USER#{user_id}",
        "sk": f"SHEET#{sheet_id}",
        "id": sheet_id,
        "name": sheet.name,
        "exercises": _exercises_to_dynamo(sheet.exercises)}
    table.put_item(Item=item)
    return sheet


@sheet_router.patch(
    "/{sheet_id}/exercises/weight",
    response_model=ExerciseWeightUpdateResponse)

def update_weight(
    sheet_id: str,
    payload: weightuptade,
    user_id: str = Depends(get_current_user)):
    sheet = _get_user_sheet(sheet_id, user_id)
    target = _find_exercise(sheet.exercises, payload.exercise_name)
    if not target:
        raise HTTPException(status_code=404, detail="exercise not found")

    old_weight = target.weight_kg
    target.weight_kg = payload.new_weight_kg

    item = {
        "pk": f"USER#{user_id}",
        "sk": f"SHEET#{sheet_id}",
        "id": sheet_id,
        "name": sheet.name,
        "exercises": _exercises_to_dynamo(sheet.exercises)}
    table.put_item(Item=item)

    return ExerciseWeightUpdateResponse(
        sheet_id=sheet_id,
        exercise_name=target.name,
        old_weight_kg=old_weight,
        new_weight_kg=payload.new_weight_kg,
        message=f"Peso atualizado de {old_weight}kg para {payload.new_weight_kg}kg")