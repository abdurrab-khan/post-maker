import secrets
from logging import getLogger
from urllib.parse import urlencode
from uuid import UUID

import jwt
from fastapi import HTTPException, Response, status
from fastapi.responses import RedirectResponse
from httpx import AsyncClient
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from src.auth.repository import AuthRepository
from src.auth.schemas import User
from src.core.config import settings
from src.github.client import GithubClient
from src.utils.utils import expiry_seconds_to_datetime, is_token_expired

logger = getLogger(__name__)


class AuthService:
    def __init__(
        self,
        repo: AuthRepository,
        http_client: AsyncClient,
        github_client: GithubClient,
    ) -> None:
        self.repo = repo
        self.http_client = http_client
        self.github_client = github_client

    async def github_login(self):
        state = secrets.token_hex(16)
        params = urlencode(
            {
                "client_id": settings.github_client_id,
                "redirect_uri": f"{settings.github_callback_url}",
                "scope": "read:user user:email",
                "state": state,
            }
        )

        response = RedirectResponse(
            f"https://github.com/login/oauth/authorize?{params}"
        )
        response.set_cookie(
            "oauth_state",
            state,
            httponly=True,
            secure=True,
            max_age=600,
            samesite="lax",
            path="/auth/github/callback",
        )

        return response

    async def github_callback(
        self,
        state: str | None = None,
        code: str | None = None,
        error: str | None = None,
        oauth_state: str | None = None,
    ):
        if error or not code:
            logger.error("GitHub callback error: %s", error)
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_callback_error"
            )
            self.__clear_state_token(response)
            return response

        logger.info("Received GitHub callback with code: %s", f"****{code[-4:]}****")

        if (
            not state
            or not oauth_state
            or not secrets.compare_digest(state, oauth_state)
        ):
            logger.error("OAuth state mismatch")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_oauth_state_mismatch"
            )
            self.__clear_state_token(response)
            return response

        # Exchange the code for an access token
        token_data = await self.github_client.get_github_token(code)
        if token_data is None:
            logger.error("Failed to exchange code for GitHub token")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_token_exchange_error"
            )
            self.__clear_state_token(response)
            return response

        scope = token_data.scope
        access_token = token_data.access_token
        refresh_token = token_data.refresh_token

        access_token_expires_in = token_data.expires_in
        refresh_token_expires_in = token_data.refresh_token_expires_in

        # Grab the user's GitHub profile information
        user_data = await self.github_client.get_github_user(access_token)
        if user_data is None:
            logger.error("Failed to fetch user profile from GitHub")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_user_fetch_error"
            )
            self.__clear_state_token(response)
            return response

        logger.info("Received user profile from GitHub: %s", user_data)

        # Converting the user data to the User schema
        try:
            user = User(
                **user_data.model_dump(),
                scope=scope,
                access_token=access_token,
                refresh_token=refresh_token,
                access_token_expiry=access_token_expires_in,
                refresh_token_expiry=refresh_token_expires_in,
            )
        except ValidationError as e:
            logger.error("Error parsing user data from GitHub: %s", e)
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_user_data_error"
            )
            self.__clear_state_token(response)
            return response

        # Create or update the user in the database
        try:
            db_user = await self.repo.upsert_user(user)
        except IntegrityError:
            logger.exception("Database integrity error while up-inserting user")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_db_integrity_error"
            )
            self.__clear_state_token(response)
            return response

        logger.info("User %s created/updated in the database", db_user.user_name)

        # Creating the redirect response to the frontend dashboard and also setting the access and refresh tokens in the cookies
        response = RedirectResponse(
            url=f"{settings.frontend_url}/dashboard",
            status_code=302,
        )

        # Generating the access token and storing them into the cookie
        access_token = self.__generate_cookie(
            response,
            db_user.id,
            settings.jwt_access_token_name,
            settings.jwt_access_token_path,
            settings.jwt_access_token_expiry,
        )

        # Generating the refresh token and storing them into the cookie
        refresh_token = self.__generate_cookie(
            response,
            db_user.id,
            settings.jwt_refresh_token_name,
            settings.jwt_refresh_token_path,
            settings.jwt_refresh_token_expiry,
        )

        if access_token is None or refresh_token is None:
            logger.error("Failed to generate access or refresh token")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_token_generation_error"
            )
            self.__clear_state_token(response)
            return response

        logger.info(
            "Access and refresh tokens generated for user %s", db_user.user_name
        )
        await self.repo.refresh_token(db_user.id, refresh_token)
        self.__clear_state_token(response)

        return response

    async def logout(self, res: Response, access_token: str | None = None):
        if access_token is None:
            logger.error("Access token is missing for sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Access token is missing",
            )

        try:
            token = jwt.decode(
                jwt=access_token, key=settings.jwt_secret, algorithms="HS256"
            )
        except Exception:
            logger.exception("Invalid access token during sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid access token"
            )

        if token.get("type") != "access":
            logger.error("Invalid token type during sign-out: %s", token.get("type"))
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token type"
            )

        user_id = token.get("sub")
        if user_id is None:
            logger.error("User ID is missing in the access token during sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="User ID is missing"
            )

        await self.repo.clear_auth_token(UUID(user_id))

        # clearing the access and refresh token from the cookie
        res.delete_cookie(
            key=settings.jwt_access_token_name,
            path=settings.jwt_access_token_path,
            httponly=True,
            secure=True,
            samesite="lax",
        )

        res.delete_cookie(
            key=settings.jwt_refresh_token_name,
            path=settings.jwt_refresh_token_path,
            httponly=True,
            secure=True,
            samesite="lax",
        )

    async def refresh_app_token(self, res: Response, refresh_token: str | None):
        if refresh_token is None:
            logger.error("Refresh token is missing in the request cookies")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token is missing",
            )

        try:
            token = jwt.decode(
                jwt=refresh_token, key=settings.jwt_secret, algorithms="HS256"
            )
        except Exception:
            logger.exception("Invalid refresh token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )

        if token.get("type") != "refresh":
            logger.error("Invalid token type: %s", token.get("type"))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
            )

        user_id = token.get("sub")
        if user_id is None:
            logger.error("User ID is missing in the token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User ID is missing"
            )

        user = await self.repo.get_user_by_id(user_id)
        if user is None:
            logger.error("User not found for ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        if user.refresh_token is None or user.refresh_token != refresh_token:
            logger.error("Refresh token mismatch for user ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token mismatch",
            )

        if is_token_expired(user.github_refresh_token_expiry):
            logger.error("Refresh token has expired for user ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired",
            )

        self.__generate_cookie(
            res,
            user.id,
            settings.jwt_access_token_name,
            settings.jwt_access_token_path,
            settings.jwt_access_token_expiry,
        )

    async def get_user_by_id(self, user_id: UUID | None):
        return await self.repo.get_user_by_id(user_id)

    def __clear_state_token(self, res: Response):
        res.delete_cookie(
            "oauth_state",
            secure=True,
            httponly=True,
            samesite="lax",
            path="/auth/github/callback",
        )

    def __generate_cookie(
        self, res: Response, user_id: UUID | None, name: str, path: str, expire_in: int
    ):
        # directly return if no user_id is there
        if user_id is None:
            return

        token_type = name.partition("_")[0]
        token = jwt.encode(
            {
                "sub": user_id.hex,
                "type": token_type,
                "exp": expiry_seconds_to_datetime(expire_in).timestamp(),
            },
            settings.jwt_secret,
            algorithm="HS256",
        )
        logger.info("Generated %s token for user ID: %s", token_type, user_id)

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
