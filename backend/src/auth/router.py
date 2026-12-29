from logging import getLogger
from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from fastapi.responses import RedirectResponse

from src.auth.dependencies import get_auth_service
from src.auth.schemas import UserResponse
from src.auth.service import AuthService
from src.core.auth import is_authenticated
from src.core.config import settings

logger = getLogger(__name__)
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/github/login")
async def github_login(service: AuthService = Depends(get_auth_service)):
    return await service.github_login()


@auth_router.get("/github/callback")
async def github_callback(
    state: str | None = None,
    code: str | None = None,
    error: str | None = None,
    oauth_state: Annotated[str | None, Cookie(alias="oauth_state")] = None,
    service: AuthService = Depends(get_auth_service),
):
    return await service.github_callback(
        code=code, state=state, error=error, oauth_state=oauth_state
    )


@auth_router.post("/logout")
async def signout(
    res: Response,
    access_token: Annotated[
        str | None, Cookie(alias=settings.jwt_access_token_name)
    ] = None,
    service: AuthService = Depends(get_auth_service),
):
    return await service.logout(res=res, access_token=access_token)


@auth_router.get(
    "/me", dependencies=[Depends(is_authenticated)], response_model=UserResponse
)
async def get_me(req: Request, service: AuthService = Depends(get_auth_service)):
    return await service.get_user_by_id(getattr(req.state, "user_id", None))


@auth_router.post("/refresh")
async def refresh_app_refresh_token(
    res: Response,
    service: AuthService = Depends(get_auth_service),
    refresh_token: Annotated[
        str | None, Cookie(alias=settings.jwt_refresh_token_name)
    ] = None,
):
    return await service.refresh_app_token(res=res, refresh_token=refresh_token)
