from logging import getLogger

from fastapi import Depends, HTTPException, Request, status

from src.github.client import GithubClient
from src.github.dependencies import get_github_client, get_github_service
from src.github.service import GithubService
from src.utils.utils import is_token_expired

logger = getLogger(__name__)


async def ensure_valid_github_auth(
    req: Request,
    github_service: GithubService = Depends(get_github_service),
    github_client: GithubClient = Depends(get_github_client),
):
    user_id = getattr(req.state, "user_id", None)
    access_token = getattr(req.state, "github_access_token", None)
    refresh_token = getattr(req.state, "github_refresh_token", None)
    access_token_expiry = getattr(req.state, "github_access_token_expiry", None)
    refresh_token_expiry = getattr(req.state, "github_refresh_token_expiry", None)

    if user_id is None:
        logger.error("User ID not found in request state")
        raise HTTPException(
            status_code=401, detail="User ID not found in request state"
        )

    if access_token is None or refresh_token is None:
        logger.error("GitHub tokens are missing for user ID: %s", user_id)
        raise HTTPException(
            status_code=401, detail="GitHub tokens are missing for the user"
        )

    if is_token_expired(refresh_token_expiry):
        logger.error("GitHub refresh token has expired for user ID: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="GitHub refresh token has expired",
        )

    if is_token_expired(access_token_expiry):
        logger.warning(
            "GitHub access token has expired for user ID: %s, attempting to refresh",
            user_id,
        )

        # Refreshing the GitHub access token using the refresh token
        try:
            new_github_access_token = await github_client.refresh_access_token(
                refresh_token
            )
        except Exception:
            logger.exception(
                "Error refreshing GitHub access token for user ID: %s", user_id
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Error refreshing GitHub access token",
            )

        if new_github_access_token is None:
            logger.error(
                "Failed to refresh GitHub access token for user ID: %s", user_id
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to refresh GitHub access token",
            )

        github_access_token = new_github_access_token
        await github_service.save_github_token(user_id, github_access_token)

        req.state.github_access_token = github_access_token
