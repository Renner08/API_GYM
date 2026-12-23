from uuid import uuid4

from boto3.dynamodb.conditions import Key
from fastapi import APIRouter, Depends

from auth import get_current_user
from database import table
from schemas import WorkoutLogCreate, WorkoutLogResponse
from sheet_router import _get_user_sheet

log_router = APIRouter(prefix="/logs", tags=["logs"])


@log_router.post("", response_model=WorkoutLogResponse)
def create_log(log: WorkoutLogCreate, user_id: str = Depends(get_current_user)):
    _get_user_sheet(log.sheet_id, user_id)
    log_id = str(uuid4())
    item = {
        "pk": f"USER#{user_id}",
        "sk": f"LOG#{log_id}",
        "id": log_id,
        **log.model_dump(mode="json")}
    table.put_item(Item=item)
    return WorkoutLogResponse(id=log_id, **log.model_dump())


@log_router.get("", response_model=list[WorkoutLogResponse])
def list_logs(user_id: str = Depends(get_current_user)):
    response = table.query(
        KeyConditionExpression=( Key("pk").eq(f"USER#{user_id}") & Key("sk").begins_with("LOG#")))
    return [WorkoutLogResponse(**item) for item in response.get("Items", [])]