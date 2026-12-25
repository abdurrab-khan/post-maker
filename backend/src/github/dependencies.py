from fastapi import Depends
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_session
from src.github.client import GithubClient
from src.github.repository import GithubRepository
from src.github.service import GithubService
from src.utils.httpx import get_httpx_client


def get_github_client(http_client: AsyncClient = Depends(get_httpx_client)):
    return GithubClient(http_client)


def get_github_service(
    db: AsyncSession = Depends(get_session),
) -> GithubService:
    return GithubService(GithubRepository(db))
