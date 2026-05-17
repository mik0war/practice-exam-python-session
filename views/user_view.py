import tkinter as tk
from tkinter import ttk, messagebox


class UserView(ttk.Frame):
    """Представление для управления пользователями."""

    def __init__(self, parent, user_controller) -> None:
        super().__init__(parent)
        self.user_controller = user_controller
        self._editing_user_id = None
        self.create_widgets()
        self.refresh_users()

    def create_widgets(self) -> None:
        self.form_frame = ttk.LabelFrame(self, text="Добавить / редактировать пользователя")
        self.form_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(self.form_frame, text="Имя:").grid(
            row=0, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.username_entry = ttk.Entry(self.form_frame, width=20)
        self.username_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Email:").grid(
            row=0, column=2, padx=5, pady=2, sticky=tk.W
        )
        self.email_entry = ttk.Entry(self.form_frame, width=25)
        self.email_entry.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(self.form_frame, text="Роль:").grid(
            row=1, column=0, padx=5, pady=2, sticky=tk.W
        )
        self.role_var = tk.StringVar(value="developer")
        ttk.Combobox(
            self.form_frame,
            textvariable=self.role_var,
            values=["admin", "manager", "developer"],
            width=12,
            state="readonly",
        ).grid(row=1, column=1, padx=5, pady=2)

        self.add_btn = ttk.Button(self.form_frame, text="Добавить", command=self.add_user)
        self.add_btn.grid(row=1, column=3, padx=5, pady=2)
        ttk.Button(self.form_frame, text="Новый пользователь", command=self._clear_form).grid(
            row=1, column=2, padx=5, pady=2
        )
        ttk.Button(self.form_frame, text="Задачи пользователя", command=self._show_tasks).grid(
            row=2, column=1, padx=5, pady=2
        )

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Удалить выбранное", command=self.delete_selected).pack(
            side=tk.RIGHT, padx=5
        )

        table_frame = ttk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "username", "email", "role")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col, heading in zip(columns, ("ID", "Имя", "Email", "Роль")):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=150)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_user_select)

    def _clear_form(self) -> None:
        self._editing_user_id = None
        self.add_btn.config(text="Добавить")
        self.form_frame.config(text="Добавить / редактировать пользователя")
        self.username_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.role_var.set("developer")

    def _on_user_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        user_id = int(self.tree.item(selected[0])["values"][0])
        user = self.user_controller.get_user(user_id)
        if not user:
            return

        self._editing_user_id = user_id
        self.add_btn.config(text="Сохранить")
        self.form_frame.config(text=f"Редактирование пользователя #{user_id}")

        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, user.username)
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, user.email)
        self.role_var.set(user.role)

    def refresh_users(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for user in self.user_controller.get_all_users():
            self.tree.insert(
                "",
                tk.END,
                values=(user.id, user.username, user.email, user.role),
            )

    def add_user(self) -> None:
        """Добавить пользователя или сохранить изменения."""
        try:
            username = self.username_entry.get().strip()
            email = self.email_entry.get().strip()
            role = self.role_var.get()

            if self._editing_user_id:
                self.user_controller.update_user(
                    self._editing_user_id,
                    username=username,
                    email=email,
                    role=role,
                )
                messagebox.showinfo("Успех", "Пользователь обновлён")
            else:
                self.user_controller.add_user(username, email, role)
                messagebox.showinfo("Успех", "Пользователь добавлен")

            self._clear_form()
            self.refresh_users()
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя")
            return
        for item in selected:
            user_id = int(self.tree.item(item)["values"][0])
            self.user_controller.delete_user(user_id)
        self._clear_form()
        self.refresh_users()

    def _show_tasks(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя")
            return
        user_id = int(self.tree.item(selected[0])["values"][0])
        tasks = self.user_controller.get_user_tasks(user_id)
        lines = "\n".join(f"- {t.title} ({t.status})" for t in tasks) or "Нет задач"
        messagebox.showinfo("Задачи пользователя", lines)
