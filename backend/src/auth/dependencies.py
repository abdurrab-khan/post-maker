from fastapi import Depends
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.repository import AuthRepository
from src.auth.service import AuthService
from src.core.db import get_session
from src.github.client import GithubClient
from src.github.dependencies import get_github_client
from src.utils.httpx import get_httpx_client


def get_auth_service(
    db: AsyncSession = Depends(get_session),
    http_client: AsyncClient = Depends(get_httpx_client),
    github_client: GithubClient = Depends(get_github_client),
) -> AuthService:
    return AuthService(AuthRepository(db), http_client, github_client)
