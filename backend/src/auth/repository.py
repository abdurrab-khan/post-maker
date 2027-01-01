from logging import getLogger
from typing import Unpack
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.auth.models import ChangeUser, UpdateUser
from src.auth.models import User as UserModel
from src.auth.schemas import User

logger = getLogger(__name__)


class AuthRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_user(self, user: User):
        """
        Create a new user in the database.

        Args:
            user: The user data to insert.

        Returns:
            The created user model.
        """
        logger.info("Creating new user with GitHub URL: %s", user.github_url)
        db_user = UserModel(**user.model_dump())
        self.db.add(db_user)
        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user

    async def update_user(self, user_id: UUID | None, **changes: Unpack[ChangeUser]):
        """
        Update a user's information in the database.

        Args:
            user_id: The UUID of the user to update.
            changes: A dictionary of changes to apply to the user.

        Returns:
            The updated user model.
        """
        if user_id is None:
            logger.error("User ID is None, cannot update user")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID is required for updating user",
            )

        user = await self.get_user_by_id(user_id)
        if user is None:
            logger.error("User not found for ID: %s", user_id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )

        data = UpdateUser.model_validate(changes).model_dump(exclude_unset=True)
        user.sqlmodel_update(data)

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_user_by_id(self, user_id: UUID | None):
        """
        Retrieve a user by their unique identifier.

        Args:
            user_id: The UUID of the user to retrieve, or None.

        Returns:
            The matching user model if found, otherwise None.
        """
        logger.info("Fetching user by ID: %s", user_id)
        return await self.db.get(UserModel, user_id)

    async def get_user_by_github_id(self, github_id: int):
        """
        Retrieve a user by their GitHub ID.

        Args:
            github_id: The GitHub ID of the user to retrieve.

        Returns:
            The matching user model if found, otherwise None.
        """
        logger.info("Fetching user by username: %s", github_id)
        return (
            await self.db.execute(
                select(UserModel).where(UserModel.github_id == github_id)
            )
        ).scalar_one_or_none()

    async def clear_auth_token(self, user_id: UUID | None):
        """
        Clear the authentication refresh token for a user.

        Args:
            user_id: The UUID of the user whose refresh token should be cleared,
                or None if no user ID is available.
        """
        user = await self.get_user_by_id(user_id)
        if user is None:
            return

        user.refresh_token = None
        self.db.add(user)
        await self.db.commit()
