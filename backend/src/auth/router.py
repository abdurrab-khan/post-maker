from logging import getLogger
from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from fastapi.responses import RedirectResponse

from src.auth.dependencies import get_auth_service
from src.auth.service import AuthService
from src.core.auth import is_authenticated
from src.core.config import settings

logger = getLogger(__name__)
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/github/login")
async def github_login(request: Request):
    query = urlencode(
        {
            "client_id": settings.github_client_id,
            "redirect_uri": str(request.url_for("github_callback")),
        }
    )
    return RedirectResponse(
        url=f"{settings.github_api_url.rstrip('/')}/login/oauth/authorize?{query}",
        status_code=status.HTTP_302_FOUND,
    )


@auth_router.get("/github/callback")
async def github_callback(
    res: Response,
    code: str,
    error: str | None = None,
    service: AuthService = Depends(get_auth_service),
):
    return await service.logged_in_by_github(res, code, error)


@auth_router.post("/sign-out", dependencies=[Depends(is_authenticated)])
async def signout(
    req: Request, res: Response, service: AuthService = Depends(get_auth_service)
):
    return await service.signout(res, getattr(req.state, "user_id", None))


@auth_router.get("/user", dependencies=[Depends(is_authenticated)])
async def get_user(req: Request, service: AuthService = Depends(get_auth_service)):
    return await service.get_user_by_id(getattr(req.state, "user_id", None))



@auth_router.post("/sign-out", dependencies=[Depends(is_authenticated)])
async def signout(
    req: Request, res: Response, service: AuthService = Depends(get_auth_service)
):
    return await service.signout(res, getattr(req.state, "user_id", None))


@auth_router.get("/me", dependencies=[Depends(is_authenticated)])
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
    return await service.refresh_app_token(res, refresh_token)
