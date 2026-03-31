"""
services/student_service.py
----------------------------
The business-logic layer of the Student Record Management System.

This module acts as the bridge between the UI layer (CLI / GUI) and the
lower-level data, algorithms, and storage layers. All CRUD operations,
validation orchestration, and algorithm dispatch happen here, keeping
the interfaces completely clean of business logic.

In-memory store:
    _store  (dict)  : { student_id (int) -> student dict }
    Provides O(1) look-up, insert, and delete by ID.

List view:
    get_all_students() returns a plain list, which is passed to algorithms.
"""

from models.student   import create_student, validate_id, validate_cwa, validate_name, validate_course
from algorithms.search import (
    linear_search_by_id,
    linear_search_by_name,
    linear_search_by_course,
    binary_search_by_id,
    binary_search_by_name,
)
from algorithms.sort  import sort_students, SORT_ALGORITHMS
from storage.file_handler import load_records, save_records, export_to_csv

from typing import List, Optional, Tuple


# ---------------------------------------------------------------------------
# In-Memory Store
# ---------------------------------------------------------------------------

_store: dict = {}   # { int(id): student_dict }


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

def initialise() -> int:
    """
    Load persisted records from disk into the in-memory store.
    Should be called once at application startup.

    Returns:
        int: Number of records loaded.
    """
    global _store
    records = load_records()
    _store  = {r["id"]: r for r in records}
    return len(_store)


def _persist() -> None:
    """Write the current in-memory store to disk after every mutation."""
    save_records(list(_store.values()))


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

def add_student(student_id, name: str, course: str, cwa) -> Tuple[bool, str]:
    """
    Validate and add a new student record to the system.

    Args:
        student_id: The proposed ID (will be cast to int after validation).
        name       (str): Full name.
        course     (str): Programme of study.
        cwa:       Cumulative Weighted Average (0–100).

    Returns:
        (True,  success_message) | (False, error_message)
    """
    try:
        sid = validate_id(student_id)
    except ValueError as e:
        return False, str(e)

    if sid in _store:
        return False, f"A student with ID {sid} already exists."

    try:
        student = create_student(sid, name, course, cwa)
    except ValueError as e:
        return False, str(e)

    _store[sid] = student
    _persist()
    return True, f"Student '{student['name']}' (ID: {sid}) added successfully."


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

def get_all_students() -> List[dict]:
    """Return all student records as an unsorted list."""
    return list(_store.values())


def get_student_by_id(student_id) -> Optional[dict]:
    """
    Fast O(1) lookup from the dictionary store.

    Returns:
        dict | None
    """
    try:
        sid = validate_id(student_id)
    except ValueError:
        return None
    return _store.get(sid)


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------

def update_student(student_id, name: str = None, course: str = None,
                   cwa=None) -> Tuple[bool, str]:
    """
    Update one or more fields of an existing student record.

    Only fields that are explicitly passed (non-None) will be updated.

    Returns:
        (True,  success_message) | (False, error_message)
    """
    try:
        sid = validate_id(student_id)
    except ValueError as e:
        return False, str(e)

    if sid not in _store:
        return False, f"No student found with ID {sid}."

    student = dict(_store[sid])   # copy — validate before committing

    try:
        if name   is not None:
            student["name"]   = validate_name(name)
        if course is not None:
            student["course"] = validate_course(course)
        if cwa    is not None:
            student["cwa"]    = validate_cwa(cwa)
    except ValueError as e:
        return False, str(e)

    _store[sid] = student
    _persist()
    return True, f"Student ID {sid} updated successfully."


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

def delete_student(student_id) -> Tuple[bool, str]:
    """
    Remove a student record from the system by ID.

    Returns:
        (True,  success_message) | (False, error_message)
    """
    try:
        sid = validate_id(student_id)
    except ValueError as e:
        return False, str(e)

    if sid not in _store:
        return False, f"No student found with ID {sid}."

    removed = _store.pop(sid)
    _persist()
    return True, f"Student '{removed['name']}' (ID: {sid}) deleted successfully."


def delete_all_students() -> Tuple[bool, str]:
    """Clear every record from the system (with confirmation expected from UI)."""
    count = len(_store)
    _store.clear()
    _persist()
    return True, f"{count} student record(s) deleted."


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def search(query: str, method: str = "linear",
           field: str = "name"):
    """
    Unified search dispatcher.

    Args:
        query  (str): The search query.
        method (str): "linear" or "binary".
        field  (str): "id", "name", or "course".

    Returns:
        list: Matching student records (always a list, possibly empty).
    """
    students = get_all_students()

    if method == "binary":
        sorted_students = sort_students(students, algorithm="3", field=field, order="asc")
        if field == "id":
            try:
                result = binary_search_by_id(sorted_students, int(query))
            except ValueError:
                return []
            return [result] if result else []
        elif field == "name":
            result = binary_search_by_name(sorted_students, query)
            return [result] if result else []
        else:
            # Binary search not applicable for course — fall back
            return linear_search_by_course(students, query)

    # Default: linear search
    if field == "id":
        try:
            result = linear_search_by_id(students, int(query))
        except ValueError:
            return []
        return [result] if result else []
    elif field == "name":
        return linear_search_by_name(students, query)
    elif field == "course":
        return linear_search_by_course(students, query)

    return []


# ---------------------------------------------------------------------------
# Sort (delegates to algorithms layer)
# ---------------------------------------------------------------------------

def sort(algorithm: str = "3", field: str = "cwa",
         order: str = "asc") -> List[dict]:
    """
    Sort and return all student records.

    Args:
        algorithm (str): "1" Bubble | "2" Insertion | "3" Merge.
        field     (str): "name" | "cwa" | "id" | "course".
        order     (str): "asc" | "desc".

    Returns:
        list: Sorted list of student dictionaries.
    """
    return sort_students(get_all_students(), algorithm=algorithm,
                         field=field, order=order)


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def get_statistics() -> dict:
    """
    Compute simple academic statistics across all records.

    Returns:
        dict with keys: count, highest_cwa, lowest_cwa, average_cwa,
                        top_student, failing_count.
    """
    students = get_all_students()
    if not students:
        return {
            "count": 0, "highest_cwa": None, "lowest_cwa": None,
            "average_cwa": None, "top_student": None, "failing_count": 0,
        }

    cwas = [s["cwa"] for s in students]
    sorted_by_cwa = sort_students(students, algorithm="3", field="cwa", order="desc")

    return {
        "count":        len(students),
        "highest_cwa":  max(cwas),
        "lowest_cwa":   min(cwas),
        "average_cwa":  round(sum(cwas) / len(cwas), 2),
        "top_student":  sorted_by_cwa[0] if sorted_by_cwa else None,
        "failing_count": sum(1 for c in cwas if c < 50.0),
    }


# ---------------------------------------------------------------------------
# Export (delegates to storage layer)
# ---------------------------------------------------------------------------

def export_csv(path: str) -> Tuple[bool, str]:
    """Export all records to a CSV file."""
    success = export_to_csv(path)
    if success:
        return True, f"Records exported to {path}"
    return False, "Export failed or no records to export."
