"""
models/student.py
-----------------
Defines the Student data structure (as a dictionary/schema) and
all validation logic. No external dependencies required.
"""

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CWA_MIN = 0.0
CWA_MAX = 100.0


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_student(student_id: int, name: str, course: str, cwa: float) -> dict:
    """
    Create a validated student record dictionary.

    Args:
        student_id (int): Unique numeric student ID.
        name       (str): Full name of the student.
        course     (str): Programme / course of study.
        cwa        (float): Cumulative Weighted Average (0.0 – 100.0).

    Returns:
        dict: A validated student record.

    Raises:
        ValueError: If any field fails validation.
    """
    validate_id(student_id)
    validate_name(name)
    validate_course(course)
    validate_cwa(cwa)

    return {
        "id":     int(student_id),
        "name":   name.strip(),
        "course": course.strip(),
        "cwa":    round(float(cwa), 2),
    }


# ---------------------------------------------------------------------------
# Field Validators  (raise ValueError with helpful messages)
# ---------------------------------------------------------------------------

def validate_id(student_id) -> int:
    """Validate that the ID is a positive integer."""
    try:
        sid = int(student_id)
    except (ValueError, TypeError):
        raise ValueError(f"Student ID must be a whole number, got: '{student_id}'")
    if sid <= 0:
        raise ValueError(f"Student ID must be a positive integer, got: {sid}")
    return sid


def validate_name(name: str) -> str:
    """Validate that the name is a non-empty string."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Student name must be a non-empty string.")
    return name.strip()


def validate_course(course: str) -> str:
    """Validate that the course is a non-empty string."""
    if not isinstance(course, str) or not course.strip():
        raise ValueError("Course must be a non-empty string.")
    return course.strip()


def validate_cwa(cwa) -> float:
    """Validate that CWA is a float within the accepted range."""
    try:
        value = float(cwa)
    except (ValueError, TypeError):
        raise ValueError(f"CWA must be a number, got: '{cwa}'")
    if not (CWA_MIN <= value <= CWA_MAX):
        raise ValueError(
            f"CWA must be between {CWA_MIN} and {CWA_MAX}, got: {value}"
        )
    return round(value, 2)


# ---------------------------------------------------------------------------
# Display Helper
# ---------------------------------------------------------------------------

def student_to_row(student: dict) -> tuple:
    """Return a display-friendly tuple for table rendering."""
    return (
        student["id"],
        student["name"],
        student["course"],
        f"{student['cwa']:.2f}",
    )


def display_student(student: dict) -> str:
    """Return a formatted single-line string representation of a student."""
    return (
        f"ID: {student['id']:<6} | "
        f"Name: {student['name']:<25} | "
        f"Course: {student['course']:<30} | "
        f"CWA: {student['cwa']:.2f}"
    )
