from pydantic import BaseModel, Field


class User(BaseModel):
    name: str
    bio: str | None = None
    location: str | None = None
    user_name: str = Field(alias="login")
    github_url: str | None = Field(alias="html_url")
    scope: str | None = None
    profile_image_url: str | None = Field(alias="avatar_url")
    github_access_token: str = Field(alias="access_token")
    github_refresh_token: str = Field(alias="refresh_token")
    github_access_token_expiry: int = Field(alias="access_token_expiry")
    github_refresh_token_expiry: int = Field(alias="refresh_token_expiry")
