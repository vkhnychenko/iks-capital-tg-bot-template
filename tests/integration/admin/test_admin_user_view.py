"""
Тест для работы с администраторами.
Тесты редактирования администратора

Тесты безопасности
"""

import pytest
from  pydantic_core import ValidationError
from starlette_admin.exceptions import FormValidationError
from sqlalchemy.exc import StatementError

from app.services.user import AdminUserService
from contextlib import nullcontext as does_not_raise

class TestAdminUserService:

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "name, username, password, is_blocked, is_super_admin, expected",

    #succeeded
    [("Test Admin", "testadmin", "testpassword123", False, False, does_not_raise()),
    ("Test Admin", "testadmin", "testpassword123", True, False, does_not_raise()),
    ("Test Admin", "testadmin", "testpassword123", False, True, does_not_raise()),

    #name validation
    ("", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),
    ("t", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),
    ("T"*101, "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),

     #username validation
    ("Test Admin", "", "testpassword123", False, False, pytest.raises(FormValidationError)),
    ("Test Admin", "t", "testpassword123", False, False, pytest.raises(FormValidationError)),
    ("Test Admin", "t"*51, "testpassword123", False, False, pytest.raises(ValidationError)),

     #password validation
    ("Test Admin", "testadmin", "", False, False, pytest.raises(FormValidationError)),
    ("Test Admin", "testadmin", "a", False, False, pytest.raises(FormValidationError)),

    #wrong boolean types
    ("Test Admin", "testadmin", "testpassword123", "False", False, pytest.raises(StatementError)),
    ("Test Admin", "testadmin", "testpassword123", False, "False", pytest.raises(StatementError)),
    ("Test Admin", "testadmin", "testpassword123", 10, False, pytest.raises(StatementError)),
    ("Test Admin", "testadmin", "testpassword123", False, 10, pytest.raises(StatementError)),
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
        """Тесты валидации полей"""
        with expected:
            user = await admin_user_service.create_admin(name=name,
                                                  username=username,
                                                  password=password,
                                                  is_blocked=is_blocked,
                                                  is_super_admin=is_super_admin
                                                  )

            assert user is not None
            assert user.name == name
            assert user.username == username
            assert user.password_hash is not None
            assert user.password_hash != password
            assert user.is_blocked == is_blocked
            assert user.is_super_admin == is_super_admin

