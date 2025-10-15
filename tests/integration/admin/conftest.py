import pytest_asyncio

from app.models.config import AppConfig
from app.services.postgres import Repository
from app.services.user import AdminUserService


@pytest_asyncio.fixture
async def admin_user_service(
        repository: Repository,
        app_config: AppConfig,
) -> AdminUserService:
    """Создаёт экземпляр AdminUserService"""
    return AdminUserService(repository=repository, config=app_config)