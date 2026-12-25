from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.github.schemas import GithubTokenResponse


class GithubRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def save_token(self, user_id: UUID, token_data: GithubTokenResponse):
        # Implement the logic to save the GitHub token data to the database
        pass
