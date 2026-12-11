from dataclasses import asdict, dataclass
from pathlib import Path

from src.storage import load_records, save_records


class ValidationError(ValueError):
    """Raised when student input fails validation."""


class DuplicateStudentError(ValueError):
    """Raised when a student ID already exists."""


class StudentNotFoundError(LookupError):
    """Raised when a student ID cannot be found."""


@dataclass(slots=True)
class Student:
    student_id: str
    name: str
    email: str
    course: str
    gpa: float

    def to_dict(self) -> dict[str, str | float]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Student":
        return cls(
            student_id=str(data.get("student_id", "")).strip(),
            name=str(data.get("name", "")).strip(),
            email=str(data.get("email", "")).strip(),
            course=str(data.get("course", "")).strip(),
            gpa=float(data.get("gpa", 0.0)),
        )


def validate_student(student_id: str, name: str, email: str, course: str, gpa_raw: str) -> Student:
    """Validate and normalize raw form inputs into a Student record."""
    clean_id = student_id.strip().upper()
    clean_name = name.strip()
    clean_email = email.strip().lower()
    clean_course = course.strip()

    if not clean_id:
        raise ValidationError("Student ID is required.")
    if not clean_name:
        raise ValidationError("Name is required.")
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        raise ValidationError("Enter a valid email address.")
    if not clean_course:
        raise ValidationError("Course is required.")

    try:
        gpa = round(float(gpa_raw.strip()), 2)
    except ValueError as exc:
        raise ValidationError("GPA must be a number.") from exc

    if not 0.0 <= gpa <= 10.0:
        raise ValidationError("GPA must be between 0.0 and 10.0.")

    return Student(
        student_id=clean_id,
        name=clean_name,
        email=clean_email,
        course=clean_course,
        gpa=gpa,
    )


class StudentService:
    """CRUD service backed by JSON storage."""

    def __init__(self, data_file: Path | None = None) -> None:
        self.data_file = data_file
        self._students: list[Student] = [
            Student.from_dict(item) for item in load_records(self.data_file)
        ]

    def _persist(self) -> None:
        save_records([s.to_dict() for s in self._students], self.data_file)

    def list_students(self, query: str = "") -> list[Student]:
        """Return students matching an optional search query across ID, name, or course."""
        needle = query.strip().lower()
        if not needle:
            return list(self._students)
        return [
            s for s in self._students
            if needle in s.student_id.lower()
            or needle in s.name.lower()
            or needle in s.course.lower()
        ]

    def get_student(self, student_id: str) -> Student:
        target = student_id.strip().upper()
        match = next((s for s in self._students if s.student_id == target), None)
        if match is None:
            raise StudentNotFoundError(f"No student found with ID '{target}'.")
        return match

    def create_student(
        self, student_id: str, name: str, email: str, course: str, gpa_raw: str
    ) -> Student:
        student = validate_student(student_id, name, email, course, gpa_raw)
        if any(s.student_id == student.student_id for s in self._students):
            raise DuplicateStudentError(f"Student ID '{student.student_id}' already exists.")

        self._students.append(student)
        self._persist()
        return student

    def update_student(
        self, student_id: str, name: str, email: str, course: str, gpa_raw: str
    ) -> Student:
        updated = validate_student(student_id, name, email, course, gpa_raw)
        for index, existing in enumerate(self._students):
            if existing.student_id == updated.student_id:
                self._students[index] = updated
                self._persist()
                return updated
        raise StudentNotFoundError(f"No student found with ID '{updated.student_id}'.")

    def delete_student(self, student_id: str) -> None:
        target = student_id.strip().upper()
        remaining = [s for s in self._students if s.student_id != target]
        if len(remaining) == len(self._students):
            raise StudentNotFoundError(f"No student found with ID '{target}'.")
        self._students = remaining
        self._persist()

    def average_gpa(self) -> float:
        if not self._students:
            return 0.0
        return round(sum(s.gpa for s in self._students) / len(self._students), 2)
