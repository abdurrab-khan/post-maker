import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings

logging.basicConfig(
    level=logging.INFO,
    datefmt="%d-%m-%Y %I:%M:%S %p",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s:%(lineno)d",
)

app = FastAPI()

# adding the middleware for cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all the routers from the different modules
from src.auth.router import auth_router

app.include_router(auth_router)
