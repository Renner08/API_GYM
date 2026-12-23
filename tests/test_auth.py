from unittest.mock import MagicMock, patch
from botocore.exceptions import ClientError
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_signup_success():
    mock_cognito = MagicMock()
    mock_cognito.sign_up.return_value = {"UserSub": "12345"}

    with patch("auth_router.cognito", mock_cognito):
        response = client.post(
            "/auth/signup",
            json={"email": "teste@email.com", "password": "Password123!"},
        )

    assert response.status_code == 200
    mock_cognito.sign_up.assert_called_once()


def test_confirm_success():
    mock_cognito = MagicMock()
    mock_cognito.confirm_sign_up.return_value = {}

    with patch("auth_router.cognito", mock_cognito):
        response = client.post(
            "/auth/confirm",
            json={"email": "teste@email.com", "code": "123456"},
        )

    assert response.status_code == 200
    mock_cognito.confirm_sign_up.assert_called_once()


def test_login_success():
    mock_cognito = MagicMock()
    mock_cognito.initiate_auth.return_value = {
        "AuthenticationResult": {
            "AccessToken": "fake-access-token",
            "IdToken": "fake-id-token",
            "RefreshToken": "fake-refresh-token",
        }
    }

    with patch("auth_router.cognito", mock_cognito):
        response = client.post(
            "/auth/login",
            json={"email": "teste@email.com", "password": "Password123!"},
        )

    assert response.status_code == 200
    assert response.json()["access_token"] == "fake-access-token"
    mock_cognito.initiate_auth.assert_called_once()


def test_login_invalid_credentials():
    mock_cognito = MagicMock()
    mock_cognito.initiate_auth.side_effect = ClientError(
        {"Error": {"Code": "NotAuthorizedException", "Message": "Incorrect username or password."}},
        "InitiateAuth",
    )

    with patch("auth_router.cognito", mock_cognito):
        response = client.post(
            "/auth/login",
            json={"email": "teste@email.com", "password": "WrongPassword!"},
        )

    assert response.status_code in (400, 401)