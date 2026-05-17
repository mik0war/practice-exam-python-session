"""Модель задачи."""

from datetime import datetime

VALID_STATUSES = ("pending", "in_progress", "completed")
VALID_PRIORITIES = (1, 2, 3)


class Task:
    """Задача с приоритетом, статусом и привязкой к проекту и исполнителю."""

    def __init__(self, title, description, priority, due_date, project_id, assignee_id) -> None:
        if not title or not str(title).strip():
            raise ValueError("Название задачи не может быть пустым")
        if priority not in VALID_PRIORITIES:
            raise ValueError("Приоритет должен быть 1, 2 или 3")
        if not isinstance(due_date, datetime):
            raise ValueError("Срок выполнения должен быть datetime")

        self.id = None
        self.title = str(title).strip()
        self.description = str(description).strip() if description else ""
        self.priority = priority
        self.status = "pending"
        self.due_date = due_date
        self.project_id = project_id
        self.assignee_id = assignee_id

    def update_status(self, new_status) -> bool:
        if new_status not in VALID_STATUSES:
            return False
        self.status = new_status
        return True

    def is_overdue(self) -> bool:
        if self.status == "completed":
            return False
        return datetime.now() > self.due_date

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "project_id": self.project_id,
            "assignee_id": self.assignee_id,
        }
