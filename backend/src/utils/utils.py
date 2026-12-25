# converting github expiry timestamp to datetime object
from datetime import UTC, datetime, timedelta


def expiry_seconds_to_datetime(expiry_seconds: int) -> datetime:
    """
    Convert GitHub expiry timestamp to a datetime object.

    Args:
        expiry_seconds (int): The expiry timestamp in seconds.

    Returns:
        datetime: The corresponding datetime object.
    """
    return datetime.now(UTC) + timedelta(seconds=expiry_seconds)


def is_token_expired(expiry_at: datetime | None) -> bool:
    """
    Check if the token is expired based on the expiry datetime.

    Args:
        expiry_at (datetime | None): The expiry datetime of the GitHub token.

    Returns:
        bool: True if the token is expired or expiry_at is None, False otherwise.
    """

    if expiry_at is None:
        return True

    return expiry_at < datetime.now(UTC)
