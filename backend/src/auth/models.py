from datetime import datetime
from typing import TypedDict
from uuid import UUID

from sqlalchemy import DateTime
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlmodel import Column, Field, SQLModel, func, text


class User(SQLModel, table=True):
    __tablename__ = "users"  # pyright: ignore[reportAssignmentType]

    id: UUID | None = Field(
        default=None,
        sa_column=Column(
            "id",
            PG_UUID(),
            primary_key=True,
            server_default=text("gen_random_uuid()"),
            nullable=False,
        ),
    )
    name: str
    bio: str | None = None
    location: str | None = None
    user_name: str = Field(unique=True)
    github_url: str = Field(unique=True)
    scope: str | None = Field(default=None)
    github_id: int = Field(unique=True, index=True)
    profile_image_url: str | None = Field(default=None)
    refresh_token: str | None = Field(default=None)
    github_access_token: str | None = Field(default=None)
    github_refresh_token: str | None = Field(default=None)
    github_access_token_expiry: datetime | None = Field(default=None)
    github_refresh_token_expiry: datetime | None = Field(default=None)
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            "created_at",
            DateTime(timezone=True),
            nullable=False,
            server_default=text("now()"),
        ),
    )
    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            "updated_at",
            DateTime(timezone=True),
            nullable=False,
            server_default=text("now()"),
            onupdate=func.now(),
        ),
    )


class ChangeUser(TypedDict, total=False):
    name: str | None
    bio: str | None
    location: str | None
    user_name: str | None
    github_url: str | None
    scope: str | None
    profile_image_url: str | None
    refresh_token: str | None
    github_access_token: str | None
    github_refresh_token: str | None
    github_access_token_expiry: datetime | None
    github_refresh_token_expiry: datetime | None


class UpdateUser(SQLModel):
    model_config = {
        "extra": "forbid"
    }  # reject any extra fields that are not defined in the model

    name: str | None = None
    bio: str | None = None
    location: str | None = None
    user_name: str | None = None
    github_url: str | None = None
    scope: str | None = None
    profile_image_url: str | None = None
    refresh_token: str | None = None
    github_access_token: str | None = None
    github_refresh_token: str | None = None
    github_access_token_expiry: datetime | None = None
    github_refresh_token_expiry: datetime | None = None
