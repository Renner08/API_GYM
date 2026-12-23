import boto3
from botocore.exceptions import ClientError
from fastapi import APIRouter, HTTPException
from config import AWS_REGION, COGNITO_CLIENT_ID
from schemas import ConfirmRequest, LoginRequest, SignUpRequest

auth_router = APIRouter(prefix="/auth", tags=["auth"])

cognito = boto3.client("cognito-idp", region_name=AWS_REGION)


@auth_router.post("/signup")
def signup(data: SignUpRequest):
    try:
        cognito.sign_up(
            ClientId=COGNITO_CLIENT_ID,
            Username=data.email,
            Password=data.password,
            UserAttributes=[{"Name": "email", "Value": data.email}])
    except ClientError as error:
        raise HTTPException(status_code=400, detail=error.response["Error"]["Message"])
    return {"message": "check your email for the confirmation code"}


@auth_router.post("/confirm")
def confirm(data: ConfirmRequest):
    try:
        cognito.confirm_sign_up(
            ClientId=COGNITO_CLIENT_ID,
            Username=data.email,
            ConfirmationCode=data.code)
    except ClientError as error:
        raise HTTPException(status_code=400, detail=error.response["Error"]["Message"])
    return {"message": "email confirmed, you can now log in"}


@auth_router.post("/login")
def login(data: LoginRequest):
    try:
        response = cognito.initiate_auth(
            ClientId=COGNITO_CLIENT_ID,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={"USERNAME": data.email, "PASSWORD": data.password})
    except ClientError as error:
        raise HTTPException(status_code=401, detail=error.response["Error"]["Message"])
    tokens = response["AuthenticationResult"]
    return {
        "access_token": tokens["AccessToken"],
        "id_token": tokens["IdToken"],
        "refresh_token": tokens["RefreshToken"]}