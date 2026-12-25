from logging import getLogger
from typing import cast
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import QueryableAttribute, defer
from sqlmodel import select

from src.auth.models import User as UserModel
from src.auth.schemas import User

logger = getLogger(__name__)

EXCLUDED_FIELDS = {"id", "created_at", "updated_at"}
EXCLUDED_OPTIONS = [
    defer(cast(QueryableAttribute, UserModel.refresh_token)),
    defer(cast(QueryableAttribute, UserModel.github_access_token)),
    defer(cast(QueryableAttribute, UserModel.github_refresh_token)),
    defer(cast(QueryableAttribute, UserModel.github_access_token_expiry)),
    defer(cast(QueryableAttribute, UserModel.github_refresh_token_expiry)),
]


class AuthRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_raw_user_by_id(self, user_id: UUID | None):
        logger.info("Fetching raw user by ID: %s", user_id)
        return await self.db.get(UserModel, user_id)

    async def get_user_by_id(self, user_id: UUID | None):
        logger.info("Fetching user by ID: %s", user_id)
        return await self.db.get(UserModel, user_id, options=EXCLUDED_OPTIONS)

    async def refresh_token(self, user_id: UUID | None, refresh_token: str):
        user = await self.get_raw_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )
        user.refresh_token = refresh_token
        self.db.add(user)
        await self.db.commit()

    async def clear_token(self, user_id: UUID | None):
        user = await self.get_raw_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )
        user.refresh_token = None
        self.db.add(user)
        await self.db.commit()

    async def github_access_token(self, user_id: UUID | None, access_token: str):
        user = await self.get_raw_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )
        user.github_access_token = access_token
        self.db.add(user)
        await self.db.commit()

    async def github_refresh_token(self, user_id: UUID | None, refresh_token: str):
        user = await self.get_raw_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )
        user.github_refresh_token = refresh_token
        self.db.add(user)
        await self.db.commit()

    async def upsert_user(self, user: User):
        logger.info("Upserting user with GitHub URL: %s", user.github_url)
        db_user = (
            await self.db.execute(
                select(UserModel).where(UserModel.github_url == user.github_url)
            )
        ).scalar_one_or_none()

        logger.info("Existing user found: %s", db_user is not None)
        if db_user is None:
            db_user = UserModel(**user.model_dump())
            self.db.add(db_user)
        else:
            logger.info("Updating existing user with ID: %s", db_user.id)
            for key, value in user.model_dump().items():
                setattr(db_user, key, value)

        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user
