"""Тесты работы с базой данных."""

import os
import sys
import tempfile
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from database.database_manager import DatabaseManager
from models.task import Task
from models.project import Project
from models.user import User


@pytest.fixture
def db():
    """Временная база данных для теста."""
    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    manager = DatabaseManager(temp.name)
    yield manager
    manager.close()
    os.unlink(temp.name)


class TestDatabaseTables:
    """Тестирование создания таблиц."""

    def test_create_tables_individually(self, db):
        db.create_user_table()
        db.create_project_table()
        db.create_task_table()
        cursor = db.connection.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = {row[0] for row in cursor.fetchall()}
        assert "users" in tables
        assert "projects" in tables
        assert "tasks" in tables

    def test_create_tables_method(self, db):
        db.create_tables()
        assert db.get_all_users() == []
        assert db.get_all_projects() == []
        assert db.get_all_tasks() == []


class TestDatabaseTaskCRUD:
    """SQL-операции с задачами."""

    def setup_data(self, db):
        db.create_tables()
        pid = db.add_project(
            Project("P", "D", datetime.now(), datetime.now() + timedelta(days=10))
        )
        uid = db.add_user(User("u", "u@t.com", "developer"))
        return pid, uid

    def test_add_and_get_task(self, db):
        pid, uid = self.setup_data(db)
        task = Task("T", "Desc", 1, datetime.now() + timedelta(days=2), pid, uid)
        task_id = db.add_task(task)
        loaded = db.get_task_by_id(task_id)
        assert loaded.title == "T"
        assert loaded.project_id == pid

    def test_update_and_delete_task(self, db):
        pid, uid = self.setup_data(db)
        task = Task("T", "D", 2, datetime.now() + timedelta(days=1), pid, uid)
        task_id = db.add_task(task)
        db.update_task(task_id, title="Updated", priority=3)
        assert db.get_task_by_id(task_id).title == "Updated"
        db.delete_task(task_id)
        assert db.get_task_by_id(task_id) is None

    def test_search_tasks(self, db):
        pid, uid = self.setup_data(db)
        db.add_task(Task("Alpha", "note", 1, datetime.now() + timedelta(days=1), pid, uid))
        db.add_task(Task("Beta", "other", 2, datetime.now() + timedelta(days=1), pid, uid))
        assert len(db.search_tasks("Alpha")) == 1
        assert len(db.search_tasks("other")) == 1

    def test_get_tasks_by_project_and_user(self, db):
        pid, uid = self.setup_data(db)
        db.add_task(Task("T1", "D", 1, datetime.now() + timedelta(days=1), pid, uid))
        assert len(db.get_tasks_by_project(pid)) == 1
        assert len(db.get_tasks_by_user(uid)) == 1


class TestDatabaseIntegrity:
    """Целостность данных при удалении."""

    def test_delete_project_removes_tasks(self, db):
        db.create_tables()
        pid = db.add_project(
            Project("P", "D", datetime.now(), datetime.now() + timedelta(days=5))
        )
        uid = db.add_user(User("u", "u@t.com", "developer"))
        db.add_task(Task("T", "D", 1, datetime.now() + timedelta(days=1), pid, uid))
        db.delete_project(pid)
        assert db.get_project_by_id(pid) is None
        assert db.get_tasks_by_project(pid) == []

    def test_delete_user_removes_assigned_tasks(self, db):
        db.create_tables()
        pid = db.add_project(
            Project("P", "D", datetime.now(), datetime.now() + timedelta(days=5))
        )
        uid = db.add_user(User("u", "u@t.com", "developer"))
        db.add_task(Task("T", "D", 1, datetime.now() + timedelta(days=1), pid, uid))
        db.delete_user(uid)
        assert db.get_user_by_id(uid) is None
        assert db.get_tasks_by_user(uid) == []

    def test_update_nonexistent_returns_false(self, db):
        db.create_tables()
        assert db.update_task(999, title="X") is False
        assert db.get_task_by_id(999) is None
