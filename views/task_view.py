import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta


class TaskView(ttk.Frame):
    """Представление для управления задачами."""

    def __init__(self, parent, task_controller, project_controller, user_controller) -> None:
        super().__init__(parent)
        self.task_controller = task_controller
        self.project_controller = project_controller
        self.user_controller = user_controller
        self._editing_task_id = None
        self.create_widgets()
        self.refresh_tasks()

    def create_widgets(self) -> None:
        self.form_frame = ttk.LabelFrame(self, text="Добавить / редактировать задачу")
        self.form_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(self.form_frame, text="Название:").grid(
            row=0, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.title_entry = ttk.Entry(self.form_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Описание:").grid(
            row=1, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.desc_entry = ttk.Entry(self.form_frame, width=30)
        self.desc_entry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Приоритет:").grid(
            row=0, column=2, padx=5, pady=2, sticky=tk.W
        )
        self.priority_var = tk.StringVar(value="2")
        ttk.Combobox(
            self.form_frame,
            textvariable=self.priority_var,
            values=["1", "2", "3"],
            width=5,
            state="readonly",
        ).grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Срок (ГГГГ-ММ-ДД):").grid(
            row=0, column=4, padx=5, pady=2, sticky=tk.W
        )
        self.due_date_var = tk.StringVar(
            value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        )
        ttk.Entry(self.form_frame, textvariable=self.due_date_var, width=12).grid(
            row=0, column=5, padx=5, pady=2
        )

        ttk.Label(self.form_frame, text="Проект:").grid(
            row=1, column=2, padx=5, pady=2, sticky=tk.W
        )
        self.project_var = tk.StringVar()
        self.project_combo = ttk.Combobox(
            self.form_frame, textvariable=self.project_var, width=22, state="readonly"
        )
        self.project_combo.grid(row=1, column=3, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Исполнитель:").grid(
            row=2, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.assignee_var = tk.StringVar()
        self.assignee_combo = ttk.Combobox(
            self.form_frame, textvariable=self.assignee_var, width=22, state="readonly"
        )
        self.assignee_combo.grid(row=2, column=1, padx=5, pady=2)

        self.add_btn = ttk.Button(self.form_frame, text="Добавить", command=self.add_task)
        self.add_btn.grid(row=2, column=3, padx=5, pady=2)
        ttk.Button(self.form_frame, text="Новая задача", command=self._clear_form).grid(
            row=2, column=4, padx=5, pady=2, columnspan=2
        )

        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(filter_frame, text="Поиск:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(filter_frame, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="Найти", command=self._search).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="Сброс", command=self.refresh_tasks).pack(
            side=tk.LEFT, padx=5
        )

        ttk.Label(filter_frame, text="Статус:").pack(side=tk.LEFT, padx=5)
        self.status_filter = tk.StringVar(value="all")
        ttk.Combobox(
            filter_frame,
            textvariable=self.status_filter,
            values=["all", "pending", "in_progress", "completed"],
            width=12,
        ).pack(side=tk.LEFT, padx=5)

        ttk.Label(filter_frame, text="Приоритет:").pack(side=tk.LEFT, padx=5)
        self.priority_filter = tk.StringVar(value="all")
        ttk.Combobox(
            filter_frame,
            textvariable=self.priority_filter,
            values=["all", "1", "2", "3"],
            width=5,
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="Фильтр", command=self._apply_filter).pack(
            side=tk.LEFT, padx=5
        )

        ttk.Separator(filter_frame, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10, pady=2
        )
        ttk.Label(filter_frame, text="Новый статус:").pack(side=tk.LEFT, padx=5)
        self.new_status_var = tk.StringVar(value="pending")
        ttk.Combobox(
            filter_frame,
            textvariable=self.new_status_var,
            values=["pending", "in_progress", "completed"],
            width=12,
            state="readonly",
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            filter_frame, text="Изменить статус", command=self._update_selected_status
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(filter_frame, text="Удалить выбранное", command=self.delete_selected).pack(
            side=tk.RIGHT, padx=5
        )

        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "title", "priority", "status", "due_date", "project_id")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col, heading in zip(
            columns,
            ("ID", "Название", "Приоритет", "Статус", "Срок", "Проект"),
        ):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=100)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_task_select)
        self._refresh_project_user_lists()

    def _refresh_project_user_lists(self) -> None:
        projects = self.project_controller.get_all_projects()
        self.project_combo["values"] = [f"{p.id}: {p.name}" for p in projects]
        users = self.user_controller.get_all_users()
        self.assignee_combo["values"] = [f"{u.id}: {u.username}" for u in users]

    @staticmethod
    def _id_from_combo(value: str) -> int:
        if not value or ":" not in value:
            raise ValueError("Выберите проект и исполнителя из списка")
        return int(value.split(":", 1)[0])

    def _parse_due_date(self) -> datetime:
        try:
            return datetime.strptime(self.due_date_var.get().strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Срок должен быть в формате ГГГГ-ММ-ДД") from exc

    def _clear_form(self) -> None:
        self._editing_task_id = None
        self.add_btn.config(text="Добавить")
        self.form_frame.config(text="Добавить / редактировать задачу")
        self.title_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.priority_var.set("2")
        self.due_date_var.set((datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
        self.project_var.set("")
        self.assignee_var.set("")
        self._refresh_project_user_lists()

    def _on_task_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        task_id = int(self.tree.item(selected[0])["values"][0])
        task = self.task_controller.get_task(task_id)
        if not task:
            return

        self._editing_task_id = task_id
        self.add_btn.config(text="Сохранить")
        self.form_frame.config(text=f"Редактирование задачи #{task_id}")

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, task.title)
        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, task.description)
        self.priority_var.set(str(task.priority))
        self.due_date_var.set(task.due_date.strftime("%Y-%m-%d"))
        self.new_status_var.set(task.status)

        self._refresh_project_user_lists()
        for project_label in self.project_combo["values"]:
            if project_label.startswith(f"{task.project_id}:"):
                self.project_var.set(project_label)
                break
        for user_label in self.assignee_combo["values"]:
            if user_label.startswith(f"{task.assignee_id}:"):
                self.assignee_var.set(user_label)
                break

    def _update_selected_status(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите задачу в таблице")
            return
        new_status = self.new_status_var.get()
        for item in selected:
            task_id = int(self.tree.item(item)["values"][0])
            if not self.task_controller.update_task_status(task_id, new_status):
                messagebox.showerror(
                    "Ошибка", f"Не удалось обновить статус задачи #{task_id}"
                )
                return
        self.refresh_tasks()
        messagebox.showinfo("Успех", "Статус задачи обновлён")

    def _insert_tasks(self, tasks) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for task in tasks:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    task.id,
                    task.title,
                    task.priority,
                    task.status,
                    task.due_date.strftime("%Y-%m-%d"),
                    task.project_id,
                ),
            )

    def refresh_tasks(self) -> None:
        self._refresh_project_user_lists()
        self._insert_tasks(self.task_controller.get_all_tasks())

    def add_task(self) -> None:
        """Добавить новую задачу или сохранить изменения выбранной."""
        try:
            title = self.title_entry.get().strip()
            description = self.desc_entry.get().strip()
            priority = int(self.priority_var.get())
            due_date = self._parse_due_date()
            project_id = self._id_from_combo(self.project_var.get())
            assignee_id = self._id_from_combo(self.assignee_var.get())

            if self._editing_task_id:
                self.task_controller.update_task(
                    self._editing_task_id,
                    title=title,
                    description=description,
                    priority=priority,
                    due_date=due_date,
                    project_id=project_id,
                    assignee_id=assignee_id,
                )
                messagebox.showinfo("Успех", "Задача обновлена")
            else:
                self.task_controller.add_task(
                    title, description, priority, due_date, project_id, assignee_id
                )
                messagebox.showinfo("Успех", "Задача добавлена")

            self._clear_form()
            self.refresh_tasks()
        except (ValueError, TypeError) as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите задачу")
            return
        editing_id = self._editing_task_id
        for item in selected:
            task_id = int(self.tree.item(item)["values"][0])
            if editing_id == task_id:
                self._clear_form()
            self.task_controller.delete_task(task_id)
        self.refresh_tasks()

    def _search(self) -> None:
        query = self.search_entry.get().strip()
        if not query:
            self.refresh_tasks()
            return
        self._insert_tasks(self.task_controller.search_tasks(query))

    def _apply_filter(self) -> None:
        status = self.status_filter.get()
        priority = self.priority_filter.get()
        tasks = self.task_controller.get_all_tasks()
        if status != "all":
            tasks = [t for t in tasks if t.status == status]
        if priority != "all":
            tasks = [t for t in tasks if str(t.priority) == priority]
        self._insert_tasks(tasks)
