from logging import getLogger
from typing import Annotated

import jwt
from fastapi import Cookie, Depends, HTTPException, Request, Response, status

from src.auth.consts import ACCESS_TOKEN_EXPIRED_CODE, REFRESH_TOKEN_EXPIRED_CODE
from src.auth.dependencies import get_auth_service
from src.auth.service import AuthService
from src.core.config import settings

logger = getLogger(__name__)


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
            detail={
                "code": ACCESS_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    try:
        token = jwt.decode(
            jwt=access_token, key=settings.jwt_secret, algorithms="HS256"
        )
    except Exception:
        logger.exception("Invalid access token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": ACCESS_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    if token.get("type") != "access":
        logger.error("Invalid token type: %s", token.get("type"))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": ACCESS_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    user_id = token.get("sub")
    if user_id is None:
        logger.error("User ID is missing in the token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": ACCESS_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    user = await auth_service.get_user_by_id(user_id)

    if user is None:
        logger.error("User not found for ID: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": ACCESS_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    if user.refresh_token is None:
        logger.error("User does not have a refresh token: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": REFRESH_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please try again.",
            },
        )

    try:
        jwt.decode(jwt=user.refresh_token, key=settings.jwt_secret, algorithms="HS256")
    except Exception:
        logger.exception("Refresh token is invalid or expired for user: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": REFRESH_TOKEN_EXPIRED_CODE,
                "message": "Authentication failed. Please log in again.",
            },
        )

    req.state.user_id = user.id
    req.state.github_access_token = user.github_access_token
    req.state.github_refresh_token = user.github_refresh_token
    req.state.github_access_token_expiry = user.github_access_token_expiry
    req.state.github_refresh_token_expiry = user.github_refresh_token_expiry
