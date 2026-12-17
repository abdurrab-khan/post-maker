from logging import getLogger
from typing import Annotated

import jwt
from fastapi import Cookie, Depends, Request

from src.auth.dependencies import get_auth_service
from src.auth.service import AuthService
from src.core.config import settings
from src.utils.utils import is_token_expired

logger = getLogger(__name__)


async def is_authenticated(
    req: Request,
    service: AuthService = Depends(get_auth_service),
    access_token: Annotated[
        str | None, Cookie(alias=settings.jwt_access_token_name)
    ] = None,
):
    if access_token is None:
        return  # raise httpexception

    try:
        token = jwt.decode(
            jwt=access_token, key=settings.jwt_secret, algorithms="HS256"
        )
    except jwt.PyJWKError:
        return  # raise httpexception

    if token.get("type") != "access":
        return

    user_id = token.get("sub")
    if user_id is None:
        return

    user = await service.get_user_by_id(user_id)
    if user is None:
        return

    github_access_token = user.github_access_token
    github_refresh_token = user.github_refresh_token

    if github_access_token is None or github_refresh_token is None:
        return

    github_refresh_token_expire = user.github_refresh_token_expiry
    if is_token_expired(github_refresh_token_expire):
        return

    github_access_token_expire = user.github_refresh_token_expiry
    if is_token_expired(github_access_token_expire):
        # refresh the github access token
        return

    req.state.user_id = user.id
    req.state.access_token = github_access_token
