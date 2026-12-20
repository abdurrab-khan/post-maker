from uuid import UUID

from src.github.repository import GithubRepository
from src.github.schemas import GithubTokenResponse


class GithubService:
    def __init__(self, repo: GithubRepository) -> None:
        self.repo = repo

    async def save_github_token(self, user_id: UUID, token_data: GithubTokenResponse):
        return await self.repo.save_token(user_id, token_data)
