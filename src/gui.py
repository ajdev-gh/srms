import tkinter as tk
from tkinter import messagebox, ttk

from src.service import (
    DuplicateStudentError,
    Student,
    StudentNotFoundError,
    StudentService,
    ValidationError,
)
from src.storage import get_data_file


class StudentApp(ttk.Frame):
    """Main GUI application for managing student records."""

    def __init__(self, master: tk.Tk, service: StudentService) -> None:
        super().__init__(master, padding=12)
        self.master = master
        self.service = service
        self.pack(fill="both", expand=True)

        self.vars: dict[str, tk.StringVar] = {
            "student_id": tk.StringVar(),
            "name": tk.StringVar(),
            "email": tk.StringVar(),
            "course": tk.StringVar(),
            "gpa": tk.StringVar(),
            "search": tk.StringVar(),
        }

        self._build_ui()
        self._refresh_table()

    def _build_ui(self) -> None:
        self.master.title("Student Record Management System")
        self.master.minsize(820, 480)

        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", pady=(0, 10))

        ttk.Label(top_bar, text="Search:").pack(side="left")
        search_entry = ttk.Entry(top_bar, textvariable=self.vars["search"], width=32)
        search_entry.pack(side="left", padx=(6, 6))
        search_entry.bind("<KeyRelease>", lambda _e: self._refresh_table())

        ttk.Button(top_bar, text="Clear Search", command=self._clear_search).pack(side="left")

        self.stats_var = tk.StringVar()
        ttk.Label(top_bar, textvariable=self.stats_var).pack(side="right")

        content = ttk.Frame(self)
        content.pack(fill="both", expand=True)

        form_box = ttk.LabelFrame(content, text="Student Details", padding=10)
        form_box.pack(side="left", fill="y", padx=(0, 12))

        fields = [
            ("Student ID", "student_id"),
            ("Full Name", "name"),
            ("Email", "email"),
            ("Course", "course"),
            ("GPA (0-10)", "gpa"),
        ]
        for row_idx, (label_text, key) in enumerate(fields):
            ttk.Label(form_box, text=label_text).grid(row=row_idx, column=0, sticky="w", pady=4)
            entry = ttk.Entry(form_box, textvariable=self.vars[key], width=26)
            entry.grid(row=row_idx, column=1, sticky="ew", padx=(8, 0), pady=4)

        btn_frame = ttk.Frame(form_box)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=(12, 0), sticky="ew")

        ttk.Button(btn_frame, text="Add", command=self._on_add).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Update", command=self._on_update).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Delete", command=self._on_delete).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Clear", command=self._clear_form).pack(side="left", expand=True, fill="x", padx=2)

        table_box = ttk.LabelFrame(content, text="Records", padding=6)
        table_box.pack(side="left", fill="both", expand=True)

        columns = ("student_id", "name", "email", "course", "gpa")
        self.tree = ttk.Treeview(table_box, columns=columns, show="headings", selectmode="browse")

        headings = {
            "student_id": ("ID", 90),
            "name": ("Name", 160),
            "email": ("Email", 180),
            "course": ("Course", 130),
            "gpa": ("GPA", 70),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")

        scrollbar = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        data_path = get_data_file(self.service.data_file)
        ttk.Label(self, text=f"Data file: {data_path}").pack(fill="x", pady=(8, 0))

    def _clear_form(self) -> None:
        for key in ("student_id", "name", "email", "course", "gpa"):
            self.vars[key].set("")
        self.tree.selection_remove(self.tree.selection())

    def _clear_search(self) -> None:
        self.vars["search"].set("")
        self._refresh_table()

    def _refresh_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        students = self.service.list_students(self.vars["search"].get())
        for student in students:
            self.tree.insert(
                "",
                "end",
                iid=student.student_id,
                values=(
                    student.student_id,
                    student.name,
                    student.email,
                    student.course,
                    f"{student.gpa:.2f}",
                ),
            )

        count = len(self.service.list_students())
        avg = self.service.average_gpa()
        self.stats_var.set(f"Total: {count} | Avg GPA: {avg:.2f}")

    def _on_select(self, _event: object) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        try:
            student: Student = self.service.get_student(selected[0])
        except StudentNotFoundError:
            return

        self.vars["student_id"].set(student.student_id)
        self.vars["name"].set(student.name)
        self.vars["email"].set(student.email)
        self.vars["course"].set(student.course)
        self.vars["gpa"].set(f"{student.gpa:.2f}")

    def _on_add(self) -> None:
        try:
            student = self.service.create_student(
                self.vars["student_id"].get(),
                self.vars["name"].get(),
                self.vars["email"].get(),
                self.vars["course"].get(),
                self.vars["gpa"].get(),
            )
        except (ValidationError, DuplicateStudentError, RuntimeError) as exc:
            messagebox.showerror("Add Failed", str(exc), parent=self.master)
            return

        self._refresh_table()
        self.tree.selection_set(student.student_id)

    def _on_update(self) -> None:
        try:
            student = self.service.update_student(
                self.vars["student_id"].get(),
                self.vars["name"].get(),
                self.vars["email"].get(),
                self.vars["course"].get(),
                self.vars["gpa"].get(),
            )
        except (ValidationError, StudentNotFoundError, RuntimeError) as exc:
            messagebox.showerror("Update Failed", str(exc), parent=self.master)
            return

        self._refresh_table()
        self.tree.selection_set(student.student_id)

    def _on_delete(self) -> None:
        target_id = self.vars["student_id"].get().strip()
        if not target_id:
            messagebox.showwarning("Delete", "Select or enter a Student ID to delete.", parent=self.master)
            return

        try:
            self.service.delete_student(target_id)
        except (StudentNotFoundError, RuntimeError) as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self.master)
            return

        self._clear_form()
        self._refresh_table()


def run_app() -> None:
    root = tk.Tk()
    service = StudentService()
    StudentApp(root, service)
    root.mainloop()
