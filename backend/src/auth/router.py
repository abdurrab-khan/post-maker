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

    # Set the response status code to 200 OK
    response = RedirectResponse(url="http://localhost:3000", status_code=302)
    return response
