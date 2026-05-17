import sqlite3
from models.task import Task
from models.project import Project
from models.user import User
from datetime import datetime


class DatabaseManager:
    """Менеджер SQLite-базы данных для системы управления задачами."""

    def __init__(self, db_path="tasks.db") -> None:
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row

    def close(self) -> None:
        """Закрыть соединение с базой данных."""
        if self.connection:
            self.connection.close()
            self.connection = None

    def create_user_table(self) -> None:
        """Создать таблицу пользователей."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL,
                registration_date TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def create_project_table(self) -> None:
        """Создать таблицу проектов."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active'
            )
            """
        )
        self.connection.commit()

    def create_task_table(self) -> None:
        """Создать таблицу задач."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                due_date TEXT NOT NULL,
                project_id INTEGER,
                assignee_id INTEGER,
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (assignee_id) REFERENCES users(id)
            )
            """
        )
        self.connection.commit()

    def create_tables(self) -> None:
        """Создать все таблицы (пользователи, проекты, задачи)."""
        self.create_user_table()
        self.create_project_table()
        self.create_task_table()

    @staticmethod
    def _parse_datetime(value):
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        return datetime.fromisoformat(value)

    def _row_to_task(self, row) -> Task:
        task = Task(
            row["title"],
            row["description"] or "",
            row["priority"],
            self._parse_datetime(row["due_date"]),
            row["project_id"],
            row["assignee_id"],
        )
        task.id = row["id"]
        task.status = row["status"]
        return task

    def _row_to_project(self, row) -> Project:
        project = Project(
            row["name"],
            row["description"] or "",
            self._parse_datetime(row["start_date"]),
            self._parse_datetime(row["end_date"]),
        )
        project.id = row["id"]
        project.status = row["status"]
        return project

    def _row_to_user(self, row) -> User:
        user = User(row["username"], row["email"], row["role"])
        user.id = row["id"]
        user.registration_date = self._parse_datetime(row["registration_date"])
        return user

    def add_task(self, task: Task) -> int:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO tasks
            (title, description, priority, status, due_date, project_id, assignee_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task.title,
                task.description,
                task.priority,
                task.status,
                task.due_date.isoformat(),
                task.project_id,
                task.assignee_id,
            ),
        )
        self.connection.commit()
        task.id = cursor.lastrowid
        return task.id

    def get_task_by_id(self, task_id) -> Task | None:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        return self._row_to_task(row) if row else None

    def get_all_tasks(self) -> list[Task]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY id")
        return [self._row_to_task(row) for row in cursor.fetchall()]

    def update_task(self, task_id, **kwargs) -> bool:
        task = self.get_task_by_id(task_id)
        if not task:
            return False
        for key, value in kwargs.items():
            if hasattr(task, key) and key != "id":
                if key == "due_date" and isinstance(value, datetime):
                    setattr(task, key, value)
                elif key == "due_date" and isinstance(value, str):
                    setattr(task, key, self._parse_datetime(value))
                else:
                    setattr(task, key, value)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE tasks SET title=?, description=?, priority=?, status=?,
            due_date=?, project_id=?, assignee_id=? WHERE id=?
            """,
            (
                task.title,
                task.description,
                task.priority,
                task.status,
                task.due_date.isoformat(),
                task.project_id,
                task.assignee_id,
                task_id,
            ),
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def delete_task(self, task_id) -> bool:
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def search_tasks(self, query) -> list[Task]:
        pattern = f"%{query}%"
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT * FROM tasks
            WHERE title LIKE ? OR description LIKE ?
            ORDER BY id
            """,
            (pattern, pattern),
        )
        return [self._row_to_task(row) for row in cursor.fetchall()]

    def get_tasks_by_project(self, project_id) -> list[Task]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM tasks WHERE project_id = ? ORDER BY id", (project_id,)
        )
        return [self._row_to_task(row) for row in cursor.fetchall()]

    def get_tasks_by_user(self, user_id) -> list[Task]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM tasks WHERE assignee_id = ? ORDER BY id", (user_id,)
        )
        return [self._row_to_task(row) for row in cursor.fetchall()]

    def add_project(self, project: Project) -> int:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO projects (name, description, start_date, end_date, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                project.name,
                project.description,
                project.start_date.isoformat(),
                project.end_date.isoformat(),
                project.status,
            ),
        )
        self.connection.commit()
        project.id = cursor.lastrowid
        return project.id

    def get_project_by_id(self, project_id) -> Project | None:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        return self._row_to_project(row) if row else None

    def get_all_projects(self) -> list[Project]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM projects ORDER BY id")
        return [self._row_to_project(row) for row in cursor.fetchall()]

    def update_project(self, project_id, **kwargs) -> bool:
        project = self.get_project_by_id(project_id)
        if not project:
            return False
        for key, value in kwargs.items():
            if hasattr(project, key) and key != "id":
                if key in ("start_date", "end_date") and isinstance(value, str):
                    setattr(project, key, self._parse_datetime(value))
                else:
                    setattr(project, key, value)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE projects SET name=?, description=?, start_date=?,
            end_date=?, status=? WHERE id=?
            """,
            (
                project.name,
                project.description,
                project.start_date.isoformat(),
                project.end_date.isoformat(),
                project.status,
                project_id,
            ),
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def delete_project(self, project_id) -> bool:
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE project_id = ?", (project_id,))
        cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def add_user(self, user: User) -> int:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO users (username, email, role, registration_date)
            VALUES (?, ?, ?, ?)
            """,
            (
                user.username,
                user.email,
                user.role,
                user.registration_date.isoformat(),
            ),
        )
        self.connection.commit()
        user.id = cursor.lastrowid
        return user.id

    def get_user_by_id(self, user_id) -> User | None:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return self._row_to_user(row) if row else None

    def get_all_users(self) -> list[User]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM users ORDER BY id")
        return [self._row_to_user(row) for row in cursor.fetchall()]

    def update_user(self, user_id, **kwargs) -> bool:
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        fields = {
            k: kwargs[k]
            for k in ("username", "email", "role")
            if k in kwargs and kwargs[k] is not None
        }
        if fields:
            user.update_info(**fields)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE users SET username=?, email=?, role=?, registration_date=?
            WHERE id=?
            """,
            (
                user.username,
                user.email,
                user.role,
                user.registration_date.isoformat(),
                user_id,
            ),
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def delete_user(self, user_id) -> bool:
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE assignee_id = ?", (user_id,))
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.connection.commit()
        return cursor.rowcount > 0
