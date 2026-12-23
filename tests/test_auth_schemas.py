import pytest
from pydantic import ValidationError
from schemas import ConfirmRequest, LoginRequest, SignUpRequest


def test_signup_valid():
    req = SignUpRequest(email="ana@example.com", password="Senha1234")
    assert req.email == "ana@example.com"


def test_signup_invalid_email():
    with pytest.raises(ValidationError):
        SignUpRequest(email="nao-e-email", password="Senha1234")


def test_signup_short_password():
    with pytest.raises(ValidationError):
        SignUpRequest(email="ana@example.com", password="123")


def test_confirm_code_must_have_6_chars():
    with pytest.raises(ValidationError):
        ConfirmRequest(email="ana@example.com", code="123")


def test_login_valid():
    req = LoginRequest(email="ana@example.com", password="qualquer")
    assert req.password == "qualquer"