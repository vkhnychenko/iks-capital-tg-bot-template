import secrets
from typing import Final

DEFAULT_PASSWORD_LENGTH: Final[int] = 8


def generate_password(length: int = DEFAULT_PASSWORD_LENGTH) -> str:
    """Генерирует случайный пароль указанной длины"""
    if length < 8:
        raise ValueError("Password length must be at least 8 characters")
    return secrets.token_urlsafe(length)
