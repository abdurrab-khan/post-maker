from datetime import datetime
from uuid import UUID

from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlmodel import Column, Field, SQLModel, func, text


class User(SQLModel, table=True):
    __tablename__ = "users"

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
    user_name: str = Field(sa_column=Column("user_name", unique=True, index=True))
    github_url: str | None = Field(
        sa_column=Column("github_url", unique=True, index=True)
    )
    scope: str | None = Field(sa_column=Column("scope", unique=False, index=True))
    profile_image_url: str | None = Field(
        sa_column=Column("profile_image_url", unique=True, index=True)
    )
    access_token: str | None = Field(
        sa_column=Column("access_token", unique=True, index=True)
    )
    refresh_token: str | None = Field(
        sa_column=Column("refresh_token", unique=True, index=True)
    )
    access_token_expiry: int | None = Field(
        sa_column=Column("access_token_expiry", unique=False, index=True)
    )
    refresh_token_expiry: int | None = Field(
        sa_column=Column("refresh_token_expiry", unique=False, index=True)
    )
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            "created_at",
            nullable=False,
            server_default=text("now()"),
        ),
    )
    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            "updated_at",
            nullable=False,
            server_default=text("now()"),
            onupdate=func.now(),
        ),
    )
