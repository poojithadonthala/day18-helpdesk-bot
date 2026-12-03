
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_AUTH_TOKEN = os.getenv("API_AUTH_TOKEN")

bearer_scheme = HTTPBearer(auto_error=False)


def authenticate_api_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    if not API_AUTH_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured.",
        )

    if credentials is None or not secrets.compare_digest(
        credentials.credentials,
        API_AUTH_TOKEN,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return True
