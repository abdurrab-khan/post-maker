from logging import getLogger
from typing import Annotated

import jwt
from fastapi import Cookie, Depends, HTTPException, Request, Response, status

from src.auth.dependencies import get_auth_service
from src.auth.service import AuthService
from src.core.config import settings

logger = getLogger(__name__)

ACCESS_TOKEN_EXPIRED_RESPONSE = {
    "code": "ACCESS_TOKEN_EXPIRED",
    "message": "Authentication failed. Please try again.",
}

REFRESH_TOKEN_EXPIRED_RESPONSE = {
    "code": "REFRESH_TOKEN_EXPIRED",
    "message": "Authentication failed. Please log in again.",
}


async def is_authenticated(
    req: Request,
    res: Response,
    auth_service: AuthService = Depends(get_auth_service),
    access_token: Annotated[
        str | None, Cookie(alias=settings.jwt_access_token_name)
    ] = None,
):
    if access_token is None:
        logger.warning("Access token is missing in the request cookies")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ACCESS_TOKEN_EXPIRED_RESPONSE,
        )

    try:
        token = jwt.decode(
            jwt=access_token, key=settings.jwt_secret, algorithms="HS256"
        )
    except Exception:
        logger.exception("Invalid access token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ACCESS_TOKEN_EXPIRED_RESPONSE,
        )

    if token.get("type") != "access":
        logger.error("Invalid token type: %s", token.get("type"))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ACCESS_TOKEN_EXPIRED_RESPONSE,
        )

    user_id = token.get("sub")
    if user_id is None:
        logger.error("User ID is missing in the token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ACCESS_TOKEN_EXPIRED_RESPONSE,
        )

    user = await auth_service.get_user_by_id(user_id)

    if user is None:
        logger.error("User not found for ID: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ACCESS_TOKEN_EXPIRED_RESPONSE,
        )

    if user.refresh_token is None:
        logger.error("User does not have a refresh token: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=REFRESH_TOKEN_EXPIRED_RESPONSE,
        )

    try:
        jwt.decode(jwt=user.refresh_token, key=settings.jwt_secret, algorithms="HS256")
    except Exception:
        logger.exception("Refresh token is invalid or expired for user: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=REFRESH_TOKEN_EXPIRED_RESPONSE,
        )

    req.state.user_id = user.id
    req.state.github_access_token = user.github_access_token
    req.state.github_refresh_token = user.github_refresh_token
    req.state.github_access_token_expiry = user.github_access_token_expiry
    req.state.github_refresh_token_expiry = user.github_refresh_token_expiry
