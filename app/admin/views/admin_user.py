import secrets
import logging

from starlette.authentication import requires
from starlette.exceptions import HTTPException
from typing import Any, Dict

import bcrypt
from starlette.requests import Request
from starlette_admin import (
    BooleanField,
    IntegerField,
    StringField,
    DateField,
    row_action,
)
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.exceptions import FormValidationError

from app.models.sql import AdminUser
from app.models.sql.mixins.timestamp import NowFunc
from app.services.postgres.repositories.user import AdminUsersRepository
from app.utils.response_templates import show_password_response

logger: logging.Logger = logging.getLogger(__name__)


class AdminView(ModelView):
    row_actions = ["view", "edit", "delete", "reset_password"]

    fields = [
        IntegerField(
            name="user_id",
            label="ID",
            exclude_from_edit=True,
            exclude_from_create=True,
        ),
        StringField(
            name="name",
            label="Name",
            required=True,
            minlength=2,
            maxlength=100,
        ),
        StringField(
            name="username",
            label="Username",
            required=True,
            exclude_from_edit=True,
            minlength=2,
            maxlength=50,
        ),
        BooleanField(
            name="is_blocked",
            label="Bot blocked",
        ),
        BooleanField(
            name="is_super_admin",
            label="Is Super Admin",
        ),
        DateField(
            name="created_at",
            label="Created at",
            exclude_from_edit=True,
            exclude_from_create=True,
        ),
    ]

    @staticmethod
    async def _generate_password(length: int = 8) -> str:
        return secrets.token_urlsafe(length)

    @staticmethod
    def _is_super_admin(request: Request) -> bool:
        return request.session["is_super_admin"]

    async def is_row_action_allowed(self, request: Request, name: str) -> bool:
        if name == "reset_password":
            return self._is_super_admin(request)
        return await super().is_row_action_allowed(request, name)

    async def before_edit(
            self, request: Request, data: Dict[str, Any], obj: Any
    ) -> None:
        try:
            from sqlalchemy import func
            obj.updated_at = func.now()
            await super().before_edit(request, data, obj)
        except:
            raise HTTPException(status_code=403, detail="Unexpected data given")

    async def create(self, request:Request, data: dict) -> Any:
        try:
            generated_password = await self._generate_password()
            admin_user = AdminUser(
                name=data["name"],
                username=data["username"],
                password=generated_password
            )
            request.state.session.add(admin_user)
            await request.state.session.commit()

            await self.after_create(request, admin_user)
        except:
            raise HTTPException(status_code=403, detail="Unexpected data given")

        return show_password_response(admin_user.password, self.identity)

    @row_action(
        name="reset_password",
        text="Reset password",
        custom_response = True,
        confirmation="Are you sure you want to reset the password?",
        icon_class="fa-solid fa-key",
        submit_btn_text="Yes, reset",
        submit_btn_class="btn-danger",
    )
    async def reset_admin_password(self, request: Request, pk: Any):
        new_password = await self._generate_password()
        hashed_password = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        admin_user = await self.find_by_pk(request, pk)

        repo = AdminUsersRepository(session=request.state.session)
        await repo.update_by_id(admin_user.user_id,
                                password=hashed_password,
                                updated_at=NowFunc)

        return show_password_response(new_password, self.identity)

    def can_create(self, request: Request) -> bool:
        return self._is_super_admin(request)

    def can_edit(self, request: Request) -> bool:
        return self._is_super_admin(request)

    def can_delete(self, request: Request) -> bool:
        return self._is_super_admin(request)
