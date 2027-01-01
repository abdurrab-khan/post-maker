from logging import getLogger
from pathlib import Path

from pydantic_settings import BaseSettings
from sqlalchemy import URL

logger = getLogger(__name__)


# The .env file lives in app/, not next to this module in app/backend/,
# so search upwards from this file instead of relying on the cwd.
settings_dir = Path(__file__).resolve().parent
env_file = next(
    (
        _parent / ".env"
        for _parent in (settings_dir, *settings_dir.parents)
        if (_parent / ".env").is_file()
    ),
    settings_dir.parent / ".env",
)


class Settings(BaseSettings):
    postgres_db: str
    postgres_port: int
    postgres_host: str
    postgres_user: str
    postgres_password: str
    database_driver: str

    # github credentials
    github_api_url: str
    github_client_id: str
    github_client_secret: str
    github_callback_url: str
    github_callback_path: str = "/auth/github/callback"

    # jwt config
    jwt_access_token_path: str = "/"
    jwt_refresh_token_path: str = "/api/auth/refresh"
    jwt_access_token_name: str = "access_token"
    jwt_refresh_token_name: str = "refresh_token"

    jwt_secret: str
    jwt_access_token_expiry: int
    jwt_refresh_token_expiry: int

    # frontend url
    frontend_url: str

    @property
    def database_url(self) -> str:
        """Single property to get the database url in the format of sqlalchemy URL.

        Returns:
            str: database url in the format of sqlalchemy URL
        """
        return URL.create(
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
            drivername=self.database_driver,
        ).render_as_string(hide_password=False)

    model_config = {
        "env_file": env_file,
        "env_file_encoding": "utf-8",
    }


logger.info(f"Using .env file: {env_file}")
settings = Settings()  # pyright: ignore[reportCallIssue]
