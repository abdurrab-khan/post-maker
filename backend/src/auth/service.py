import secrets
from logging import getLogger
from urllib.parse import urlencode
from uuid import UUID

import jwt
from fastapi import HTTPException, Response, status
from fastapi.responses import RedirectResponse
from httpx import AsyncClient

from src.auth.consts import ACCESS_TOKEN_EXPIRED_CODE, REFRESH_TOKEN_EXPIRED_CODE
from src.auth.cookies import (
    clear_access_token,
    clear_refresh_token,
    clear_state_token,
    generate_access_token,
    generate_refresh_token,
    generate_state_token,
)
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

    async def get_user_by_id(self, user_id: UUID | None):
        """Retrieve a user by their ID.

        Args:
            user_id: The ID of the user to retrieve.

        Returns:
            The user associated with the given ID, or None if not found.
        """
        return await self.repo.get_user_by_id(user_id)

    async def github_login(self):
        """Initiate the GitHub OAuth login flow.

        Generates a random OAuth state token, stores it in an HTTP-only cookie,
        and redirects the user to GitHub's authorization page.
        """
        state = secrets.token_hex(16)
        params = urlencode(
            {
                "client_id": settings.github_client_id,
                "redirect_uri": f"{settings.github_callback_url}",
                "scope": "read:user user:email repo",
                "state": state,
            }
        )

        response = RedirectResponse(
            f"https://github.com/login/oauth/authorize?{params}"
        )
        generate_state_token(response, state, settings.github_callback_path)

        return response

    async def github_callback(
        self,
        state: str | None = None,
        code: str | None = None,
        error: str | None = None,
        oauth_state: str | None = None,
    ):
        """Handle the GitHub OAuth callback.

        Validate the OAuth state, exchange the authorization code for GitHub
        credentials, fetch the user's profile, persist the user, and set the
        application's access and refresh token cookies before redirecting to the
        frontend dashboard.

        Args:
            state: The OAuth state returned by GitHub.
            code: The authorization code returned by GitHub.
            error: An optional error returned by GitHub.
            oauth_state: The OAuth state stored in the HTTP-only cookie.

        Returns:
            A redirect response to the frontend dashboard or login page.
        """
        if error or not code:
            logger.error("GitHub callback error: %s", error)
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_callback_error"
            )
            clear_state_token(response, settings.github_callback_path)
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
            clear_state_token(response, settings.github_callback_path)
            return response

        # Exchange the code for an access token
        token_data = await self.github_client.get_github_token(code)
        if token_data is None:
            logger.error("Failed to exchange code for GitHub token")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_token_exchange_error"
            )
            clear_state_token(response, settings.github_callback_path)
            return response

        scope = token_data.scope
        github_access_token = token_data.access_token
        github_refresh_token = token_data.refresh_token

        access_token_expires_in = token_data.expires_in
        refresh_token_expires_in = token_data.refresh_token_expires_in

        # Grab the user's GitHub profile information
        user_data = await self.github_client.get_github_user(github_access_token)
        if user_data is None:
            logger.error("Failed to fetch user profile from GitHub")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_user_fetch_error"
            )
            clear_state_token(response, settings.github_callback_path)
            return response

        logger.info("Received user profile from GitHub: %s", user_data)

        try:
            # Creating brand new user object if user is not found in the database
            user = await self.repo.get_user_by_github_id(user_data.id)
            if user is None:
                new_user = User(
                    **user_data.model_dump(),
                    scope=scope,
                    github_access_token=github_access_token,
                    github_refresh_token=github_refresh_token,
                    github_access_token_expiry=access_token_expires_in,
                    github_refresh_token_expiry=refresh_token_expires_in,
                )
                user = await self.repo.create_user(new_user)
            else:
                # Updating existing user object with new GitHub credentials and scope
                user = await self.repo.update_user(
                    user.id,
                    scope=scope,
                    github_access_token=github_access_token,
                    github_refresh_token=github_refresh_token,
                    github_access_token_expiry=expiry_seconds_to_datetime(
                        access_token_expires_in
                    ),
                    github_refresh_token_expiry=expiry_seconds_to_datetime(
                        refresh_token_expires_in
                    ),
                )
        except Exception:
            logger.exception("Error creating/updating user in the database")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_user_data_error"
            )
            clear_state_token(response, settings.github_callback_path)
            return response

        logger.info(
            "User %s successfully created/updated in the database", user.user_name
        )

        # Creating the redirect response to the frontend dashboard and also setting the access and refresh tokens in the cookies
        response = RedirectResponse(
            url=f"{settings.frontend_url}/dashboard",
            status_code=302,
        )

        # Generating the access token and storing them into the cookie
        access_token = generate_access_token(response, user.id)

        # Generating the refresh token and storing them into the cookie
        refresh_token = generate_refresh_token(response, user.id)

        if access_token is None or refresh_token is None:
            logger.error("Failed to generate access or refresh token")
            response = RedirectResponse(
                url=f"{settings.frontend_url}/login?error=github_token_generation_error"
            )
            clear_state_token(response, settings.github_callback_path)
            return response

        logger.info("Access and refresh tokens generated for user %s", user.user_name)

        await self.repo.update_user(user.id, refresh_token=refresh_token)
        clear_state_token(response, settings.github_callback_path)

        return response

    async def logout(self, res: Response, access_token: str | None = None):
        if access_token is None:
            logger.error("Access token is missing for sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Access token is missing. Please log in again.",
            )

        try:
            token = jwt.decode(
                jwt=access_token, key=settings.jwt_secret, algorithms="HS256"
            )
        except Exception:
            logger.exception("Invalid access token during sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Access token is invalid. Please log",
            )

        if token.get("type") != "access":
            logger.error("Invalid token type during sign-out: %s", token.get("type"))
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token type. Please log in again.",
            )

        user_id = token.get("sub")
        if user_id is None:
            logger.error("User ID is missing in the access token during sign-out")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID is missing in the token. Please log in again.",
            )

        await self.repo.clear_auth_token(UUID(user_id))

        # clearing the access and refresh token from the cookie
        clear_access_token(res)
        clear_refresh_token(res)

    async def refresh_app_token(self, res: Response, refresh_token: str | None):
        """Refresh the application's access token using a valid refresh token.

        Validates the provided refresh token JWT, ensures it matches the token
        stored for the user, verifies the GitHub refresh token has not expired,
        and sets a new access token cookie on the response.

        Args:
            res: The response on which the new access token cookie is set.
            refresh_token: The refresh token JWT from the request cookies.

        Raises:
            HTTPException: If the refresh token is missing, invalid, mismatched,
                expired, or the associated user cannot be found.
        """
        if refresh_token is None:
            logger.error("Refresh token is missing in the request cookies")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        try:
            token = jwt.decode(
                jwt=refresh_token, key=settings.jwt_secret, algorithms="HS256"
            )
        except Exception:
            logger.exception("Invalid refresh token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        if token.get("type") != "refresh":
            logger.error("Invalid token type: %s", token.get("type"))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        user_id = token.get("sub")
        if user_id is None:
            logger.error("User ID is missing in the token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        user = await self.repo.get_user_by_id(user_id)
        if user is None:
            logger.error("User not found for ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        if user.refresh_token is None or user.refresh_token != refresh_token:
            logger.error("Refresh token mismatch for user ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        if is_token_expired(user.github_refresh_token_expiry):
            logger.error("Refresh token has expired for user ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": REFRESH_TOKEN_EXPIRED_CODE,
                    "message": "Authentication failed. Please log in again.",
                },
            )

        generate_access_token(res, user.id)
