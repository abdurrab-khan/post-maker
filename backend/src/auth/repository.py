from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.auth.models import User as UserModel
from src.auth.schemas import User


class AuthRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_user_by_id(self, user_id: UUID | None):
        return await self.db.get(UserModel, user_id)

    async def upsert_user(self, user: User):
        db_user = (
            await self.db.execute(
                select(UserModel).where(UserModel.github_url == user.github_url)
            )
        ).first()

        if db_user is None:
            db_user = UserModel(**user.model_dump())
            self.db.add(db_user)
        else:
            for key, value in user.model_dump().items():
                setattr(db_user, key, value)

        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user
