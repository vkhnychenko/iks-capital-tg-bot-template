import secrets
from typing import Any, Optional

import bcrypt
from aiogram.types import User as AiogramUser

from app.models.dto import AdminUserDto, UserDto
from app.models.sql import User, AdminUser

from .base import BaseService
from ..models.sql.mixins.timestamp import NowFunc
from ..utils.password import generate_password


class AdminUserService(BaseService):
    async def get_by_username(self, username: str) -> AdminUserDto | None:
        obj = await self.repository.admin_users.get_by_username(username=username)
        if obj is None:
            return None
        return obj.dto()

    async def create_admin(self, name: str, username: str, password: str, **kwargs) -> AdminUserDto:
        admin_user = AdminUser(
            name=name,
            username=username,
            password=password,
            **kwargs
        )
        self.session.add(admin_user)
        await self.session.flush()
        return admin_user.dto()

    async def reset_password(self, user_id: int) -> str:
        try:
            new_password = generate_password()
            admin_user = await self.repository.admin_users.get_by_id(user_id)

            admin_user.password = new_password
            admin_user.updated_at = NowFunc

            if not admin_user:
                raise ValueError(f"Admin user with ID {user_id} not found")

            self.logger.info(f"Password reset successfully for admin ID: {user_id}")
            return new_password

        except Exception as e:
             self.logger.exception(f"Failed to reset password for admin {user_id}: {e}")
             raise

    async def update_password(self, username: str, new_password: str) -> bool:
        """Обновляет пароль админа по username."""
        try:
            hashed_password = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode(
                "utf-8"
            )
            updated_admin = await self.repository.admin_users.update(
                username=username, password=hashed_password
            )
            if updated_admin:
                self.logger.info(f"Password updated successfully for admin: {username}")
                return True
            return False
        except Exception as e:
            self.logger.exception(f"Failed to update password for admin {username}: {e}")
            return False


class UserService(BaseService):
    async def create(
        self,
        aiogram_user: AiogramUser,
        language: str = "en",
    ) -> UserDto:
        db_user: User = User(
            telegram_id=aiogram_user.id,
            name=aiogram_user.full_name,
            username=aiogram_user.username,
            language=language,
            language_code=aiogram_user.language_code,
        )

        self.session.add(db_user)
        await self.session.flush()
        return db_user.dto()

    async def get(self, user_id: int) -> Optional[UserDto]:
        user = await self.repository.users.get(user_id=user_id)
        if user is None:
            return None
        return user.dto()

    async def get_by_tg_id(self, telegram_id: int) -> Optional[UserDto]:
        user = await self.repository.users.get_by_tg_id(telegram_id=telegram_id)
        if user is None:
            return None
        return user.dto()

    async def get_all(self) -> list[UserDto] | None:
        """Получить всех пользователей."""
        users = await self.repository.users.get_all()
        if not users:
            return None
        return [user.dto() for user in users]

    async def count(self) -> int:
        return await self.repository.users.count()

    async def update(self, user: UserDto, **data: Any) -> Optional[UserDto]:
        for key, value in data.items():
            setattr(user, key, value)
        user_db = await self.repository.users.update(user_id=user.user_id, **user.model_state)
        if user_db is None:
            self.logger.error(f"User: {user.user_id} not found for updated!")
            return None
        self.logger.info(f"User: {user.user_id} was updated")
        return user_db.dto()

    async def delete(self, user_id: int) -> None:
        return await self.repository.users.delete(user_id=user_id)
