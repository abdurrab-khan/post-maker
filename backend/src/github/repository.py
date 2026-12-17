from sqlalchemy.ext.asyncio import AsyncSession


class GithubRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
