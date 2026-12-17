from datetime import datetime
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
    user_name: str = Field(unique=True, index=True)
    github_url: str = Field(unique=True, index=True)
    scope: str | None = Field(default=None, index=True)
    profile_image_url: str | None = Field(default=None, index=True)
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
