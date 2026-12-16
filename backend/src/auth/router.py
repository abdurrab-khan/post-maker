from logging import getLogger

from fastapi import APIRouter, Depends, Response

from src.auth.dependencies import get_auth_service

logger = getLogger(__name__)
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/github/callback")
async def github_callback(
    res: Response,
    code: str,
    error: str | None = None,
    service=Depends(get_auth_service),
):
    return await service.logged_in_by_github(res, code, error)
