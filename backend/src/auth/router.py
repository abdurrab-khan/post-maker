from logging import getLogger

from fastapi import APIRouter, Depends

from src.auth.dependencies import get_auth_service

logger = getLogger(__name__)
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/github/callback")
async def github_callback(
    code: str, error: str | None = None, service=Depends(get_auth_service)
):
    return await service.get_user_by_github_code(code, error)
