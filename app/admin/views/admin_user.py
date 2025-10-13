import logging

from starlette.requests import Request
from starlette_admin import (
    BooleanField,
    IntegerField,
    StringField,
)
from starlette_admin.contrib.sqla import ModelView

logger: logging.Logger = logging.getLogger(__name__)


class AdminView(ModelView):
    fields = [
        IntegerField(
            name="user_id",
            label="ID",
            exclude_from_edit=True,
        ),
        StringField(
            name="name",
            label="Name",
        ),
        StringField(
            name="username",
            label="Username",
            exclude_from_edit=True,
        ),
        StringField(
            name="password",
            label="Password",
            exclude_from_edit=True,
        ),
        BooleanField(
            name="is_blocked",
            label="Bot blocked",
            exclude_from_edit=True,
        ),
        BooleanField(
            name="is_super_admin",
            label="Is Super Admin",
            exclude_from_edit=True,
        ),
    ]

    def can_create(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False