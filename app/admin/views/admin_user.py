import logging
from typing import Any, Dict

from sqlalchemy import func
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette_admin import (
    BooleanField,
    DateField,
    IntegerField,
    StringField,
    row_action,
)
from starlette_admin.contrib.sqla import ModelView

from app.utils.password import generate_password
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
    def _is_super_admin(request: Request) -> bool:
        return request.session["is_super_admin"]

    async def is_row_action_allowed(self, request: Request, name: str) -> bool:
        if name == "reset_password":
            return self._is_super_admin(request)
        return await super().is_row_action_allowed(request, name)

    async def before_edit(self, request: Request, data: Dict[str, Any], obj: Any) -> None:
        try:
            obj.updated_at = func.now()
            await super().before_edit(request, data, obj)
        except Exception:
            raise HTTPException(status_code=403, detail="Unexpected data given")

    async def before_create(
            self, request: Request, data: Dict[str, Any], obj: Any
    ) -> None:
        try:
            generated_password = generate_password()
            obj.password = generated_password
            request.state.generated_password = generated_password

        except Exception as e:
            logger.exception(f"Failed to prepare data: {e}")
            raise HTTPException(status_code=403, detail="Failed to prepare data")

    async def after_create(self, request: Request, obj: Any) -> None:
        try:
            generated_password = request.state.generated_password
            if generated_password:
                show_password_response(generated_password, self.identity)
                logger.info(f"Admin {obj.username} created with password: {generated_password}")

        except Exception as e:
            logger.exception(f"Error in after_create: {e}")


    @row_action(
        name="reset_password",
        text="Reset password",
        custom_response=True,
        confirmation="Are you sure you want to reset the password?",
        icon_class="fa-solid fa-key",
        submit_btn_text="Yes, reset",
        submit_btn_class="btn-danger",
    )
    async def reset_admin_password(self, request: Request, pk: Any):
        try:
            admin_service = request.state.admin_user_service
            new_password = await admin_service.reset_password(int(pk))

            return show_password_response(new_password, self.identity)

        except Exception:
            logger.exception(f"Failed to reset password for admin {pk}")
            raise HTTPException(status_code=403, detail="Failed to reset password ")

    def can_create(self, request: Request) -> bool:
        return self._is_super_admin(request)

    def can_edit(self, request: Request) -> bool:
        return self._is_super_admin(request)

    def can_delete(self, request: Request) -> bool:
        return self._is_super_admin(request)
