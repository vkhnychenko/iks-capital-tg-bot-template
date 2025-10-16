from unittest.mock import MagicMock
from starlette.requests import Request

import pytest_asyncio

from app.admin.views import AdminView
from app.models.config import AppConfig
from app.models.sql import AdminUser
from app.services.postgres import Repository
from app.services.user import AdminUserService


@pytest_asyncio.fixture
async def admin_view():
    return AdminView(model=AdminUser)

@pytest_asyncio.fixture
async def mock_request(test_admin_user):
    request = MagicMock(spec=Request)
    request.session = test_admin_user.dto().model_dump()
    request.state.admin_user_service = admin_user_service
    return request

@pytest_asyncio.fixture
async def mock_super_admin_request(test_super_admin_user):
    request = MagicMock(spec=Request)
    request.session = test_super_admin_user.dto().model_dump()
    request.state.admin_user_service = admin_user_service
    return request


@pytest_asyncio.fixture
async def admin_user_service(
        repository: Repository,
        app_config: AppConfig,
) -> AdminUserService:
    """Создаёт экземпляр AdminUserService"""
    return AdminUserService(repository=repository, config=app_config)

@pytest_asyncio.fixture
async def create_test_admin(repository: Repository):

    async def _impl(
        name: str = "Test Admin",
        username: str = "testadmin",
        password: str = "testpassword123",
        is_blocked: bool = False,
        is_super_admin: bool = False,
    ) -> AdminUser:
        admin_user = AdminUser(
            name=name,
            username=username,
            password=password,
            is_blocked=is_blocked,
            is_super_admin=is_super_admin,
        )

        repository.session.add(admin_user)
        await repository.session.flush()
        return admin_user

    return _impl

@pytest_asyncio.fixture
async def test_admin_user(create_test_admin) -> AdminUser:
    return await create_test_admin(
        name="Test Admin",
        username="testadmin",
        password="testpassword123",
        is_blocked=False,
        is_super_admin=False,
    )

@pytest_asyncio.fixture
async def test_super_admin_user(create_test_admin) -> AdminUser:
    return await create_test_admin(
        name="Test Admin",
        username="testadmin",
        password="testpassword123",
        is_blocked=False,
        is_super_admin=True,
    )
