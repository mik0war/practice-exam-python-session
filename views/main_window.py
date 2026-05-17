# Главное окно приложения согласно README.md

import tkinter as tk
from tkinter import ttk, messagebox
from views.task_view import TaskView
from views.project_view import ProjectView
from views.user_view import UserView


class MainWindow(tk.Tk):
    """Главное окно с меню и вкладками для задач, проектов и пользователей."""

    def __init__(
        self, task_controller, project_controller, user_controller
    ) -> None:
        super().__init__()
        self.title("Система управления задачами")
        self.geometry("950x650")

        self.task_controller = task_controller
        self.project_controller = project_controller
        self.user_controller = user_controller

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.task_view = TaskView(
            self.notebook, task_controller, project_controller, user_controller
        )
        self.project_view = ProjectView(self.notebook, project_controller)
        self.user_view = UserView(self.notebook, user_controller)

        self.notebook.add(self.task_view, text="Задачи")
        self.notebook.add(self.project_view, text="Проекты")
        self.notebook.add(self.user_view, text="Пользователи")

        self._create_menu()

    def _create_menu(self) -> None:
        """Создать меню приложения."""
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Обновить все", command=self._refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.destroy)
        menubar.add_cascade(label="Файл", menu=file_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Задачи", command=lambda: self._show_tab(0))
        view_menu.add_command(label="Проекты", command=lambda: self._show_tab(1))
        view_menu.add_command(label="Пользователи", command=lambda: self._show_tab(2))
        menubar.add_cascade(label="Вид", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(
            label="О программе",
            command=lambda: messagebox.showinfo(
                "О программе",
                "Система управления задачами\nMVC + SQLite + tkinter",
            ),
        )
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.config(menu=menubar)

    def _show_tab(self, index: int) -> None:
        """Переключить вкладку по индексу."""
        if 0 <= index < self.notebook.index("end"):
            self.notebook.select(index)

    def _refresh_all(self) -> None:
        """Обновить данные на всех вкладках."""
        self.task_view.refresh_tasks()
        self.project_view.refresh_projects()
        self.user_view.refresh_users()
