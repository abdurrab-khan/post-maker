from httpx import AsyncClient


async def get_httpx_client():
    """
    Returns an instance of httpx.AsyncClient for making HTTP requests.
    """
    async with AsyncClient() as client:
        yield client
