from pydantic import BaseModel, Field


class User(BaseModel):
    name: str
    bio: str | None = None
    location: str | None = None
    user_name: str = Field(alias="login")
    github_url: str | None = Field(alias="html_url")
    scope: str | None = None
    profile_image_url: str | None = Field(alias="avatar_url")
    access_token: str
    refresh_token: str
    access_token_expiry: int
    refresh_token_expiry: int
