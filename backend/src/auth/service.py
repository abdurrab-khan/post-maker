from logging import getLogger
from uuid import UUID

import jwt
from fastapi import Response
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

    async def logged_in_by_github(
        self,
        res: Response,
        code: str,
        error: str | None = None,
    ):
        if error or not code:
            logger.error("GitHub callback error: %s", error)
            return RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_callback_error"
            )

        logger.info("Received GitHub callback with code: %s", f"****{code[-4:]}****")

        # Exchange the code for an access token
        token_data = await self.__get_access_token(code)
        if token_data is None:
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_token_exchange_error"
            )

        scope = token_data.get("scope")
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")

        access_token_expires_in = token_data.get("expires_in")
        refresh_token_expires_in = token_data.get("refresh_token_expires_in")

        if not access_token or not refresh_token or not scope:
            logger.error(
                "Failed to obtain key values scope (%s), access_token (%s), refresh_token (%s) from GitHub",
                scope,
                access_token,
                refresh_token,
            )
            return RedirectResponse(
                url=f"${settings.frontend_url}/login?error=github_token_error"
            )

        # Grab the user's GitHub profile information
        user_data = await self.__get_github_user(access_token)
        if user_data is None:
            logger.error("Failed to fetch user profile from GitHub")
            return RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_user_fetch_error"
            )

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
                url=f"{settings.frontend_url}/login?error=github_user_data_error"
            )

        # Create or update the user in the database
        try:
            db_user = await self.repo.upsert_user(user)
        except IntegrityError:
            logger.exception("Database integrity error while upserting user")
            return RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_db_integrity_error"
            )

        logger.info("User %s created/updated in the database", db_user.user_name)

        # GENERATE ACCESS TOKEN
        self.__generate_cookie(
            res,
            db_user.id,
            settings.jwt_access_token_name,
            settings.jwt_access_token_path,
            settings.jwt_access_token_expiry,
        )

        # GENERATE REFRESH TOKEN
        refresh_token = self.__generate_cookie(
            res,
            db_user.id,
            settings.jwt_refresh_token_name,
            settings.jwt_refresh_token_path,
            settings.jwt_refresh_token_expiry,
        )

        if access_token is None or refresh_token is None:
            logger.error("Failed to generate access or refresh token")
            return RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_token_generation_error"
            )

        logger.info(
            "Access and refresh tokens generated for user %s", db_user.user_name
        )
        await self.repo.refresh_token(db_user.id, refresh_token)

        return RedirectResponse(
            url=f"{settings.frontend_url}/login?success=github_login_success",
            status_code=302,
        )

    def __generate_cookie(
        self, res: Response, user_id: UUID | None, name: str, path: str, expire_in: int
    ):
        # directly return if no user_id is there
        if user_id is None:
            return

        token = jwt.encode(
            {"sub": user_id.hex, "exp": expire_in},
            settings.jwt_secret,
            algorithm="HS256",
        )
        res.set_cookie(
            key=name,
            path=path,
            value=token,
            secure=True,
            httponly=True,
            samesite="lax",
            max_age=expire_in,
        )
        return token

    async def __get_access_token(self, code: str):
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

    async def __get_github_user(self, access_token: str):
        try:
            user_response = await self.http_client.get(
                f"{settings.github_api_url}/user",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            return user_response.json()
        except Exception:
            logger.exception("Error fetching user profile from GitHub")
            return None
