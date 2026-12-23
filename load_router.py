from decimal import Decimal
from uuid import uuid4

from boto3.dynamodb.conditions import Key
from fastapi import APIRouter, Depends

from auth import get_current_user
from database import table
from schemas import LoadProgressCreate, LoadProgressResponse

load_router = APIRouter(prefix="/loads", tags=["loads"])


@load_router.post("", response_model=LoadProgressResponse)
def create_load(load: LoadProgressCreate, user_id: str = Depends(get_current_user)):
    load_id = str(uuid4())
    data = load.model_dump(mode="json")
    data["weight_kg"] = Decimal(str(data["weight_kg"]))

    item = {
        "pk": f"USER#{user_id}",
        "sk": f"LOAD#{load_id}",
        "id": load_id,
        **data}
    table.put_item(Item=item)
    return LoadProgressResponse(id=load_id, **load.model_dump())


@load_router.get("", response_model=list[LoadProgressResponse])
def list_loads(user_id: str = Depends(get_current_user)):
    response = table.query(
        KeyConditionExpression=(
            Key("pk").eq(f"USER#{user_id}") & Key("sk").begins_with("LOAD#")))
    return [LoadProgressResponse(**item) for item in response.get("Items", [])]