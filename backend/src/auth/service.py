from logging import getLogger

from fastapi.responses import RedirectResponse
from httpx import AsyncClient
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from src.auth.repository import AuthRepository
from src.auth.schemas import User
from src.core.config import settings

logger = getLogger(__name__)


class AuthService:
    def __init__(self, repo: AuthRepository, http_client: AsyncClient) -> None:
        self.repo = repo
        self.http_client = http_client

    async def get_user_by_github_code(
        self,
        code: str,
        error: str | None = None,
    ):
        if error or not code:
            logger.error("GitHub callback error: %s", error)
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_callback_error"
            )

        logger.info("Received GitHub callback with code: %s", f"****{code[-4:]}****")

        # Exchange the code for an access token
        try:
            token_response = await self.http_client.post(
                f"{settings.github_url}/login/oauth/access_token",
                json={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "code": code,
                },
                headers={"Accept": "application/json"},
            )
            token_data = token_response.json()
        except Exception:
            logger.exception("Error exchanging code for access token")
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_token_exchange_error"
            )

        scope = token_data.get("scope")
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")

        access_token_expires_in = token_data.get("expires_in")
        refresh_token_expires_in = token_data.get("refresh_token_expires_in")

        if not access_token:
            logger.error("Failed to obtain access token from GitHub: %s", token_data)
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_token_error"
            )

        if not refresh_token:
            logger.error("Failed to obtain refresh token from GitHub: %s", token_data)
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_refresh_token_error"
            )

        if not scope:
            logger.error("Failed to obtain scope from GitHub: %s", token_data)
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_scope_error"
            )

        # Grab the user's GitHub profile information
        logger.info(
            "Fetching user profile from GitHub with access token: %s",
            f"****{access_token[-4:]}****",
        )
        user_response = await self.http_client.get(
            f"{settings.github_api_url}/user",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        user_data = user_response.json()

        logger.info("Received user profile from GitHub: %s", user_data)

        # Converting the user data to the User schema
        try:
            user = User(
                **user_data,
                scope=scope,
                access_token=access_token,
                refresh_token=refresh_token,
                access_token_expiry=access_token_expires_in,
                refresh_token_expiry=refresh_token_expires_in,
            )
        except ValidationError as e:
            logger.error("Error parsing user data from GitHub: %s", e)
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_user_data_error"
            )

        # Create or update the user in the database
        try:
            db_user = await self.repo.upsert_user(user)
        except IntegrityError:
            logger.exception("Database integrity error while upserting user")
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_db_integrity_error"
            )

        logger.info("User %s created/updated in the database", db_user.user_name)

        # Todo: set the user session or JWT token here for authentication

        return RedirectResponse(
            url=f"{settings.frontend_url}/login?success=github_login_success",
            status_code=302,
        )
