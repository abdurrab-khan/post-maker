from src.github.repository import GithubRepository


class GithubService:
    def __init__(self, repo: GithubRepository) -> None:
        self.repo = repo
