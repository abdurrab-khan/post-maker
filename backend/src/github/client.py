from logging import getLogger

from fastapi import Depends

from src.core.config import settings
from src.github.schemas import GithubError, GithubTokenResponse, GithubUser
from src.utils.httpx import get_httpx_client

logger = getLogger(__name__)


class GithubClient:
    def __init__(self, http_client=Depends(get_httpx_client)) -> None:
        self.http_client = http_client

    async def get_github_user(self, access_token: str) -> GithubUser | None:
        try:
            user_response = await self.http_client.get(
                f"{settings.github_api_url}/user",
                headers={"Authorization": f"Bearer {access_token}"},
            )

            user_data: GithubUser | GithubError = user_response.json()
            if user_data:
                return None

        except Exception:
            logger.exception("Error fetching user profile from GitHub")
            return None

    async def get_github_token(self, code: str) -> GithubTokenResponse | None:
        try:
            token_response = await self.http_client.post(
                url="https://github.com/login/oauth/access_token",
                json={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "code": code,
                },
                headers={"Accept": "application/json"},
            )
            return token_response.json()
        except Exception:
            logger.exception("Error fetching access_token from GitHub")
            return None
