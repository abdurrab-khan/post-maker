import logging

from fastapi import FastAPI

logging.basicConfig(
    level=logging.INFO,
    datefmt="%d-%m-%Y %I:%M:%S %p",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s:%(lineno)d",
)

app = FastAPI()

# Register all the routers from the different modules
from src.auth.router import auth_router

app.include_router(auth_router)
