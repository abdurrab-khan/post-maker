from logging import getLogger

from fastapi import Depends
from httpx import AsyncClient

from src.core.config import settings
from src.github.schemas import GithubTokenResponse, GithubUser
from src.utils.httpx import get_httpx_client

logger = getLogger(__name__)


class GithubClient:
    def __init__(self, http_client: AsyncClient = Depends(get_httpx_client)) -> None:
        self.http_client = http_client

    async def get_github_user(self, access_token: str) -> GithubUser | None:
        """Fetch the authenticated GitHub user's profile.

        Args:
            access_token: A valid GitHub OAuth access token.

        Returns:
            A GithubUser instance if successful, otherwise None.
        """
        try:
            user_response = await self.http_client.get(
                f"{settings.github_api_url}/user",
                headers={"Authorization": f"Bearer {access_token}"},
            )

            user_data = user_response.json()
            logger.info(
                "Received GitHub user profile: %s",
                f"****{user_data.get('login', '')[-4:]}****",
            )

            return GithubUser(**user_data)
        except Exception:
            logger.exception("Error fetching user profile from GitHub")
            return None

    async def get_github_token(self, code: str) -> GithubTokenResponse | None:
        """Exchange a GitHub OAuth authorization code for an access token.

        Args:
            code: The OAuth authorization code returned by GitHub.

        Returns:
            A GithubTokenResponse instance if successful, otherwise None.
        """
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

            token_data = token_response.json()
            logger.info(
                "Received GitHub token response: %s",
                f"****{token_data.get('access_token', '')[-4:]}****",
            )

            return GithubTokenResponse(**token_data)
        except Exception:
            logger.exception("Error exchanging code for GitHub token")
            return None

    async def refresh_access_token(
        self, refresh_token: str
    ) -> GithubTokenResponse | None:
        """Refresh a GitHub OAuth access token.

        Args:
            refresh_token: The refresh token issued by GitHub.

        Returns:
            A GithubTokenResponse instance if successful, otherwise None.
        """
        try:
            token_response = await self.http_client.post(
                url="https://github.com/login/oauth/access_token",
                json={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                },
                headers={"Accept": "application/json"},
            )

            token_data = token_response.json()
            logger.info(
                "Received GitHub token refresh response: %s",
                f"****{token_data.get('access_token', '')[-4:]}****",
            )

            return GithubTokenResponse(**token_data)
        except Exception:
            logger.exception("Error refreshing GitHub access token")
            return None
