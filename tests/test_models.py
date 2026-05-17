"""Тесты моделей Task, Project, User."""

import sys
import os
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.task import Task
from models.project import Project
from models.user import User


class TestTaskModel:
    """Тестирование модели Task."""

    def test_create_task(self):
        due = datetime.now() + timedelta(days=3)
        task = Task("Заголовок", "Описание", 2, due, 1, 1)
        assert task.title == "Заголовок"
        assert task.priority == 2
        assert task.status == "pending"
        assert task.id is None

    def test_update_status_valid(self):
        task = Task("T", "D", 1, datetime.now() + timedelta(days=1), 1, 1)
        assert task.update_status("in_progress") is True
        assert task.status == "in_progress"

    def test_update_status_invalid(self):
        task = Task("T", "D", 1, datetime.now() + timedelta(days=1), 1, 1)
        assert task.update_status("wrong") is False
        assert task.status == "pending"

    def test_is_overdue_pending(self):
        task = Task("T", "D", 1, datetime.now() - timedelta(days=1), 1, 1)
        assert task.is_overdue() is True

    def test_is_overdue_completed(self):
        task = Task("T", "D", 1, datetime.now() - timedelta(days=1), 1, 1)
        task.update_status("completed")
        assert task.is_overdue() is False

    def test_to_dict(self):
        due = datetime(2026, 6, 1, 12, 0, 0)
        task = Task("T", "D", 3, due, 2, 3)
        task.id = 10
        task.update_status("completed")
        data = task.to_dict()
        assert data["id"] == 10
        assert data["priority"] == 3
        assert data["status"] == "completed"
        assert "due_date" in data

    def test_validation_empty_title(self):
        with pytest.raises(ValueError):
            Task("", "D", 1, datetime.now(), 1, 1)

    def test_validation_invalid_priority(self):
        with pytest.raises(ValueError):
            Task("T", "D", 5, datetime.now(), 1, 1)


class TestProjectModel:
    """Тестирование модели Project."""

    def test_create_project(self):
        start = datetime.now()
        end = start + timedelta(days=10)
        project = Project("Проект", "Описание", start, end)
        assert project.name == "Проект"
        assert project.status == "active"

    def test_update_status(self):
        start = datetime.now()
        end = start + timedelta(days=5)
        project = Project("P", "D", start, end)
        assert project.update_status("on_hold") is True
        assert project.status == "on_hold"

    def test_get_progress_at_start(self):
        start = datetime.now() + timedelta(days=5)
        end = start + timedelta(days=10)
        project = Project("P", "D", start, end)
        assert project.get_progress() == 0.0

    def test_get_progress_at_end(self):
        start = datetime.now() - timedelta(days=20)
        end = datetime.now() - timedelta(days=1)
        project = Project("P", "D", start, end)
        assert project.get_progress() == 100.0

    def test_validation_end_before_start(self):
        start = datetime.now()
        end = start - timedelta(days=1)
        with pytest.raises(ValueError):
            Project("P", "D", start, end)

    def test_to_dict(self):
        start = datetime(2026, 1, 1)
        end = datetime(2026, 12, 31)
        project = Project("P", "D", start, end)
        project.id = 5
        data = project.to_dict()
        assert data["id"] == 5
        assert data["name"] == "P"


class TestUserModel:
    """Тестирование модели User."""

    def test_create_user(self):
        user = User("ivan", "ivan@test.com", "developer")
        assert user.username == "ivan"
        assert user.role == "developer"
        assert isinstance(user.registration_date, datetime)

    def test_update_info(self):
        user = User("old", "old@test.com", "developer")
        user.update_info(username="new", email="new@test.com", role="manager")
        assert user.username == "new"
        assert user.role == "manager"

    def test_invalid_email_on_create(self):
        with pytest.raises(ValueError):
            User("u", "not-an-email", "developer")

    def test_invalid_role(self):
        with pytest.raises(ValueError):
            User("u", "u@test.com", "guest")

    def test_to_dict(self):
        user = User("u", "u@test.com", "admin")
        user.id = 7
        data = user.to_dict()
        assert data["id"] == 7
        assert data["email"] == "u@test.com"

    def test_is_valid_email(self):
        user = User("u", "u@test.com", "developer")
        assert user._is_valid_email("a@b.co") is True
        assert user._is_valid_email("bad") is False
