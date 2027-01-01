from httpx import AsyncClient


async def get_httpx_client():
    """
    Asynchronously yield an HTTPX AsyncClient for making HTTP requests.

    This asynchronous generator creates a new ``httpx.AsyncClient`` and yields
    it to the caller, ensuring the client is properly closed after use via the
    async context manager.

    Yields:
        httpx.AsyncClient: An asynchronous HTTP client for making HTTP requests.
    """
    async with AsyncClient() as client:
        yield client
