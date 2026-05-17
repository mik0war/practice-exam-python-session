"""Модель пользователя."""

from datetime import datetime
import re

VALID_ROLES = ("admin", "manager", "developer")
EMAIL_PATTERN = re.compile(r"^[\w.\-]+@[\w.\-]+\.\w+$")


class User:
    """Пользователь системы с ролью и email."""

    def __init__(self, username, email, role) -> None:
        if not username or not str(username).strip():
            raise ValueError("Имя пользователя не может быть пустым")
        if not self._is_valid_email(email):
            raise ValueError("Некорректный email")
        if role not in VALID_ROLES:
            raise ValueError("Роль должна быть admin, manager или developer")

        self.id = None
        self.username = str(username).strip()
        self.email = str(email).strip()
        self.role = role
        self.registration_date = datetime.now()

    def _is_valid_email(self, email) -> bool:
        if not email or not str(email).strip():
            return False
        return bool(EMAIL_PATTERN.match(str(email).strip()))

    def update_info(self, username=None, email=None, role=None) -> None:
        if username is not None:
            if not str(username).strip():
                raise ValueError("Имя пользователя не может быть пустым")
            self.username = str(username).strip()
        if email is not None:
            if not self._is_valid_email(email):
                raise ValueError("Некорректный email")
            self.email = str(email).strip()
        if role is not None:
            if role not in VALID_ROLES:
                raise ValueError("Роль должна быть admin, manager или developer")
            self.role = role

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "registration_date": (
                self.registration_date.isoformat() if self.registration_date else None
            ),
        }
