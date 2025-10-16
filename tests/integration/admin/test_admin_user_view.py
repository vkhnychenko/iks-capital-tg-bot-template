from contextlib import nullcontext as does_not_raise

import bcrypt
import pytest
from pydantic_core import ValidationError
from sqlalchemy.exc import StatementError
from starlette_admin.exceptions import FormValidationError

from app.models.sql import AdminUser
from app.services.user import AdminUserService


class TestAdminUserService:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "name, username, password, is_blocked, is_super_admin, expected",
        # succeeded
        [
            ("Test Admin", "testadmin", "testpassword123", False, False, does_not_raise()),
            ("Test Admin", "testadmin", "testpassword123", True, False, does_not_raise()),
            ("Test Admin", "testadmin", "testpassword123", False, True, does_not_raise()),
            # name validation
            ("", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),
            ("t", "testadmin", "testpassword123", False, False, pytest.raises(ValidationError)),
            (
                "T" * 101,
                "testadmin",
                "testpassword123",
                False,
                False,
                pytest.raises(ValidationError),
            ),
            # username validation
            (
                "Test Admin",
                "",
                "testpassword123",
                False,
                False,
                pytest.raises(FormValidationError),
            ),
            (
                "Test Admin",
                "t",
                "testpassword123",
                False,
                False,
                pytest.raises(FormValidationError),
            ),
            (
                "Test Admin",
                "t" * 51,
                "testpassword123",
                False,
                False,
                pytest.raises(ValidationError),
            ),
            # password validation
            ("Test Admin", "testadmin", "", False, False, pytest.raises(FormValidationError)),
            ("Test Admin", "testadmin", "a", False, False, pytest.raises(FormValidationError)),
            # wrong boolean types
            (
                "Test Admin",
                "testadmin",
                "testpassword123",
                "False",
                False,
                pytest.raises(StatementError),
            ),
            (
                "Test Admin",
                "testadmin",
                "testpassword123",
                False,
                "False",
                pytest.raises(StatementError),
            ),
            (
                "Test Admin",
                "testadmin",
                "testpassword123",
                10,
                False,
                pytest.raises(StatementError),
            ),
            (
                "Test Admin",
                "testadmin",
                "testpassword123",
                False,
                10,
                pytest.raises(StatementError),
            ),
        ],
    )
    async def test_create_admin(
        self,
        admin_user_service: AdminUserService,
        name: str,
        username: str,
        password: str,
        is_blocked: bool,
        is_super_admin: bool,
        expected,
    ):
        """Тесты валидации полей"""
        with expected:
            user = await admin_user_service.create_admin(
                name=name,
                username=username,
                password=password,
                is_blocked=is_blocked,
                is_super_admin=is_super_admin,
            )

            assert user is not None
            assert user.name == name
            assert user.username == username
            assert user.password_hash is not None
            assert user.password_hash != password
            assert user.is_blocked == is_blocked
            assert user.is_super_admin == is_super_admin

    @pytest.mark.asyncio
    @pytest.mark.edit
    async def test_edit_admin(
        self, create_test_admin, repository, admin_user_service, user_service
    ):
        """Тесты редактирования полей"""
        test_admin = await create_test_admin(
            name="Test name",
            username="test_username",
            password="qwertyui",
            is_blocked=False,
            is_super_admin=False,
        )
        await repository.session.commit()

        test_admin.name = "new test name"
        test_admin.is_blocked = True
        test_admin.is_super_admin = True

        await repository.session.commit()

        updated_admin = await repository.session.get(AdminUser, test_admin.user_id)

        assert updated_admin.name == "new test name"
        assert updated_admin.is_blocked is True
        assert updated_admin.is_super_admin is True

    @pytest.mark.asyncio
    @pytest.mark.edit
    async def test_update_password_admin(self, test_admin_user, repository, admin_user_service):
        """Тест обновления пароля администратора"""

        new_password = await admin_user_service.reset_password(test_admin_user.user_id)
        is_valid = bcrypt.checkpw(
            new_password.encode("utf-8"), test_admin_user.password.encode("utf-8")
        )

        assert isinstance(new_password, str)
        assert is_valid is True

    @pytest.mark.asyncio
    @pytest.mark.edit
    async def test_is_super_admin_user(
        self, mock_request, mock_super_admin_request, create_test_admin, admin_view
    ):
        """Проверка прав доступа"""

        await create_test_admin(
            name="Test Admin",
            username="testadmin",
            password="testpassword123",
            is_blocked=False,
            is_super_admin=False,
        )
        await create_test_admin(
            name="Test Admin",
            username="testadmin",
            password="testpassword123",
            is_blocked=False,
            is_super_admin=True,
        )

        admin_can_create = admin_view.can_create(mock_request)
        super_admin_can_create = admin_view.can_create(mock_super_admin_request)

        admin_can_edit = admin_view.can_edit(mock_request)
        super_admin_can_edit = admin_view.can_edit(mock_super_admin_request)

        assert admin_can_create is False
        assert super_admin_can_create is True

        assert admin_can_edit is False
        assert super_admin_can_edit is True
