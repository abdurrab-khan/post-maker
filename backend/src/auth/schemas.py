from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_serializer
from pydantic.alias_generators import to_camel

from src.utils.utils import expiry_seconds_to_datetime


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

    @field_serializer("github_access_token_expiry", "github_refresh_token_expiry")
    def serialize_expiry(self, value: int) -> datetime:
        return expiry_seconds_to_datetime(value)


class UserResponse(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: UUID
    location: str | None = None
    github_url: str | None = None
    profile_image_url: str | None = None
    created_at: datetime
    user_name: str
    name: str
    bio: str | None = None
    scope: str | None = None
    updated_at: datetime
