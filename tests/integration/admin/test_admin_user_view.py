"""
Тесты редактирования администратора
Тесты валидации полей
Тесты безопасности
"""

import pytest
from  pydantic_core import ValidationError
from starlette_admin.exceptions import FormValidationError
from sqlalchemy.exc import StatementError

from app.services.user import AdminUserService
from contextlib import nullcontext as does_not_raise

class TestAdminUserService:
    """Тесты для работы с администраторами."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "name, username, password, is_blocked, is_super_admin, expected",

    [("Test Admin", "testadmin", "testpassword123", False, False, does_not_raise()),
    ("Test Admin", "testadmin", "testpassword123", True, False, does_not_raise()),
    ("Test Admin", "testadmin", "testpassword123", False, True, does_not_raise()),
    ("", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),#пустая name строка
    ("t", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),#один символ в name строке
    ("Test Admin", "", "testpassword123", False, False, pytest.raises(FormValidationError)),#пустая username строка
    ("Test Admin", "t", "testpassword123", False, False, pytest.raises(FormValidationError)),
    #один символ в username строке
    ("Test Admin", "testadmin", "", False, False, pytest.raises(FormValidationError)),#пустая password строка
    ("Test Admin", "testadmin", "testpassword123", "False", False, pytest.raises(StatementError)),
    #str is_blocked строка
    ("Test Admin", "testadmin", "testpassword123", False, "False", pytest.raises(StatementError)),
    #str is_super_admin строка
    ("T"*101, "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),#name строка > 100
    ("Test Admin", "t"*51, "testpassword123", False, False, pytest.raises(ValidationError)),#username строка > 50
    ]
    )
    async def test_create_admin_user(self,
                                     admin_user_service: AdminUserService,
                                     name: str,
                                     username: str,
                                     password: str,
                                     is_blocked: bool,
                                     is_super_admin: bool,
                                     expected):
        """Тест для создания администратора"""
        with expected:
            user = await admin_user_service.create_admin(name=name,
                                                  username=username,
                                                  password=password,
                                                  is_blocked=is_blocked,
                                                  is_super_admin=is_super_admin
                                                  )
            await admin_user_service.edit

            assert user is not None
            assert user.name == name
            assert user.username == username
            assert user.password_hash is not None
            assert user.password_hash != password
            assert user.is_blocked == is_blocked
            assert user.is_super_admin == is_super_admin

