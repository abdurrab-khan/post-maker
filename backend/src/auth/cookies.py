from logging import getLogger
from uuid import UUID

import jwt
from fastapi import Response

from src.core.config import settings
from src.utils.utils import expiry_seconds_to_datetime

logger = getLogger(__name__)


def generate_access_token(res: Response, user_id: UUID | None):
    """Generate a signed JWT access token and store it in an HTTP-only cookie.

    Args:
        res: The response object on which to set the cookie.
        user_id: The ID to embed in the token's subject. If None, no cookie
            is set.

    Returns:
        The generated JWT string, or None if ``user_id`` is None.
    """
    if user_id is None:
        return

    token = jwt.encode(
        {
            "sub": user_id.hex,
            "type": "access",
            "exp": expiry_seconds_to_datetime(
                settings.jwt_access_token_expiry
            ).timestamp(),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )

    logger.info("Generated access token for user ID: %s", user_id)

    res.set_cookie(
        key=settings.jwt_access_token_name,
        path=settings.jwt_access_token_path,
        value=token,
        secure=True,
        httponly=True,
        samesite="lax",
        max_age=settings.jwt_access_token_expiry,
    )

    return token


def generate_refresh_token(res: Response, user_id: UUID | None):
    """Generate a signed JWT refresh token and store it in an HTTP-only cookie.

    Args:
        res: The response object on which to set the cookie.
        user_id: The ID to embed in the token's subject. If None, no cookie
            is set.

    Returns:
        The generated JWT string, or None if ``user_id`` is None.
    """
    if user_id is None:
        return

    token = jwt.encode(
        {
            "sub": user_id.hex,
            "type": "refresh",
            "exp": expiry_seconds_to_datetime(
                settings.jwt_refresh_token_expiry
            ).timestamp(),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )

    logger.info("Generated refresh token for user ID: %s", user_id)

    res.set_cookie(
        key=settings.jwt_refresh_token_name,
        path=settings.jwt_refresh_token_path,
        value=token,
        secure=True,
        httponly=True,
        samesite="lax",
        max_age=settings.jwt_refresh_token_expiry,
    )

    return token


def generate_state_token(res: Response, state: str, path: str):
    """Generate a state token for OAuth and store it in an HTTP-only cookie.

    Args:
        res: The response object on which to set the cookie.
        state: The state string to store in the cookie.
    """
    res.set_cookie(
        "oauth_state",
        state,
        path=path,
        secure=True,
        max_age=600,
        httponly=True,
        samesite="lax",
    )


def clear_refresh_token(res: Response):
    """
    Clear the application's access token cookie from the response.

    Args:
        res: The response from which the access token cookie will be cleared.
    """
    res.delete_cookie(
        key=settings.jwt_refresh_token_name,
        path=settings.jwt_refresh_token_path,
        httponly=True,
        secure=True,
        samesite="lax",
    )


def clear_access_token(res: Response):
    """
    Clear the application's access token cookie from the response.

    Args:
        res: The response from which the access token cookie will be cleared.
    """
    res.delete_cookie(
        key=settings.jwt_access_token_name,
        path=settings.jwt_access_token_path,
        httponly=True,
        secure=True,
        samesite="lax",
    )


def clear_state_token(res: Response, path: str):
    """Clear the OAuth state cookie from the response.

    Args:
        res: The response whose OAuth state cookie will be deleted.
    """
    res.delete_cookie(
        "oauth_state",
        secure=True,
        httponly=True,
        samesite="lax",
        path=path,
    )
