import time
from logging import getLogger

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

logger = getLogger(__name__)
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/github/callback")
def github_callback(code: str):
    logger.info("Received GitHub callback with code: %s", code)
    print("Code is: ", code)

    # sleep for 5 seconds to simulate processing time
    time.sleep(5)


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
