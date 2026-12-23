import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from config import AWS_REGION, COGNITO_CLIENT_ID, COGNITO_USER_POOL_ID


ISSUER = f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{COGNITO_USER_POOL_ID}"
JWKS_URL = f"{ISSUER}/.well-known/jwks.json"

bearer_scheme = HTTPBearer()
_jwks_cache = None


def get_jwks():
    global _jwks_cache
    if _jwks_cache is not None:
        return _jwks_cache
    response = httpx.get(JWKS_URL)
    response.raise_for_status()
    _jwks_cache = response.json()
    return _jwks_cache


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            get_jwks(),
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False})
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    if ( payload.get("token_use") != "access" or payload.get("client_id") != COGNITO_CLIENT_ID):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload["sub"]