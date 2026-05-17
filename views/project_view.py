import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta


class ProjectView(ttk.Frame):
    """Представление для управления проектами."""

    def __init__(self, parent, project_controller) -> None:
        super().__init__(parent)
        self.project_controller = project_controller
        self._editing_project_id = None
        self.create_widgets()
        self.refresh_projects()

    def create_widgets(self) -> None:
        self.form_frame = ttk.LabelFrame(self, text="Добавить / редактировать проект")
        self.form_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(self.form_frame, text="Название:").grid(
            row=0, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.name_entry = ttk.Entry(self.form_frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Описание:").grid(
            row=1, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.desc_entry = ttk.Entry(self.form_frame, width=30)
        self.desc_entry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Статус:").grid(
            row=1, column=2, padx=5, pady=2, sticky=tk.W
        )
        self.status_var = tk.StringVar(value="active")
        ttk.Combobox(
            self.form_frame,
            textvariable=self.status_var,
            values=["active", "completed", "on_hold"],
            width=12,
            state="readonly",
        ).grid(row=1, column=3, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Дней до конца:").grid(
            row=0, column=2, padx=5, pady=2, sticky=tk.W
        )
        self.duration_var = tk.StringVar(value="30")
        ttk.Entry(self.form_frame, textvariable=self.duration_var, width=8).grid(
            row=0, column=3, padx=5, pady=2
        )

        self.add_btn = ttk.Button(self.form_frame, text="Добавить", command=self.add_project)
        self.add_btn.grid(row=2, column=1, padx=5, pady=2)
        ttk.Button(self.form_frame, text="Новый проект", command=self._clear_form).grid(
            row=2, column=0, padx=5, pady=2
        )
        ttk.Button(self.form_frame, text="Прогресс", command=self._show_progress).grid(
            row=2, column=2, padx=5, pady=2
        )
        ttk.Button(self.form_frame, text="Задачи проекта", command=self._show_tasks).grid(
            row=2, column=3, padx=5, pady=2
        )

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Удалить выбранное", command=self.delete_selected).pack(
            side=tk.RIGHT, padx=5
        )

        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "name", "status", "start_date", "end_date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col, heading in zip(
            columns, ("ID", "Название", "Статус", "Начало", "Окончание")
        ):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=120)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_project_select)

    def _clear_form(self) -> None:
        self._editing_project_id = None
        self.add_btn.config(text="Добавить")
        self.form_frame.config(text="Добавить / редактировать проект")
        self.name_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.status_var.set("active")
        self.duration_var.set("30")

    def _on_project_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        project_id = int(self.tree.item(selected[0])["values"][0])
        project = self.project_controller.get_project(project_id)
        if not project:
            return

        self._editing_project_id = project_id
        self.add_btn.config(text="Сохранить")
        self.form_frame.config(text=f"Редактирование проекта #{project_id}")

        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, project.name)
        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, project.description)
        self.status_var.set(project.status)
        days = max(1, (project.end_date - project.start_date).days)
        self.duration_var.set(str(days))

    def refresh_projects(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for project in self.project_controller.get_all_projects():
            self.tree.insert(
                "",
                tk.END,
                values=(
                    project.id,
                    project.name,
                    project.status,
                    project.start_date.strftime("%Y-%m-%d"),
                    project.end_date.strftime("%Y-%m-%d"),
                ),
            )

    def add_project(self) -> None:
        """Добавить новый проект или сохранить изменения."""
        try:
            name = self.name_entry.get().strip()
            description = self.desc_entry.get().strip()
            days = int(self.duration_var.get())
            if days < 1:
                raise ValueError("Срок проекта должен быть не менее 1 дня")

            if self._editing_project_id:
                project = self.project_controller.get_project(self._editing_project_id)
                start = project.start_date if project else datetime.now()
                end = start + timedelta(days=days)
                self.project_controller.update_project(
                    self._editing_project_id,
                    name=name,
                    description=description,
                    end_date=end,
                    status=self.status_var.get(),
                )
                messagebox.showinfo("Успех", "Проект обновлён")
            else:
                start = datetime.now()
                end = start + timedelta(days=days)
                self.project_controller.add_project(name, description, start, end)
                messagebox.showinfo("Успех", "Проект добавлен")

            self._clear_form()
            self.refresh_projects()
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        for item in selected:
            project_id = int(self.tree.item(item)["values"][0])
            self.project_controller.delete_project(project_id)
        self._clear_form()
        self.refresh_projects()

    def _show_progress(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        project_id = int(self.tree.item(selected[0])["values"][0])
        project = self.project_controller.get_project(project_id)
        tasks = self.project_controller.db_manager.get_tasks_by_project(project_id)
        completed = sum(1 for t in tasks if t.status == "completed")
        total = len(tasks)
        progress = self.project_controller.get_project_progress(project_id)

        if total == 0:
            time_progress = project.get_progress() if project else 0.0
            messagebox.showinfo(
                "Прогресс",
                f"У проекта нет задач — прогресс по задачам: 0%.\n\n"
                f"Прогресс по срокам: {time_progress:.1f}%",
            )
        else:
            messagebox.showinfo(
                "Прогресс",
                f"Выполнено задач: {completed} из {total}\n"
                f"Прогресс по задачам: {progress:.1f}%",
            )

    def _show_tasks(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        project_id = int(self.tree.item(selected[0])["values"][0])
        tasks = self.project_controller.db_manager.get_tasks_by_project(project_id)
        lines = "\n".join(f"- {t.title} ({t.status})" for t in tasks) or "Нет задач"
        messagebox.showinfo("Задачи проекта", lines)
