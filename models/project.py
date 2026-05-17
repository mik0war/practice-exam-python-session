"""Модель проекта."""

from datetime import datetime

VALID_STATUSES = ("active", "completed", "on_hold")


class Project:
    """Проект с датами начала/окончания и статусом."""

    def __init__(self, name, description, start_date, end_date) -> None:
        if not name or not str(name).strip():
            raise ValueError("Название проекта не может быть пустым")
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            raise ValueError("Даты должны быть datetime")
        if end_date < start_date:
            raise ValueError("Дата окончания не может быть раньше даты начала")

        self.id = None
        self.name = str(name).strip()
        self.description = str(description).strip() if description else ""
        self.start_date = start_date
        self.end_date = end_date
        self.status = "active"

    def update_status(self, new_status) -> bool:
        if new_status not in VALID_STATUSES:
            return False
        self.status = new_status
        return True

    def get_progress(self) -> float:
        now = datetime.now()
        if now <= self.start_date:
            return 0.0
        if now >= self.end_date:
            return 100.0
        total = (self.end_date - self.start_date).total_seconds()
        if total <= 0:
            return 100.0
        elapsed = (now - self.start_date).total_seconds()
        return min(100.0, max(0.0, (elapsed / total) * 100))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "status": self.status,
        }
