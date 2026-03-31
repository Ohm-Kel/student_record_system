"""
algorithms/search.py
--------------------
Provides Linear Search and Binary Search over a list of student dictionaries.
Each function returns the matching student(s) or an empty list — never crashes.
"""

from typing import List, Optional


# ---------------------------------------------------------------------------
# Linear Search  — O(n), works on any unsorted list
# ---------------------------------------------------------------------------

def linear_search_by_id(students: List[dict], target_id: int) -> Optional[dict]:
    """
    Scan every record and return the first student whose ID matches.

    Args:
        students  (list): List of student dictionaries.
        target_id (int):  The ID to search for.

    Returns:
        dict | None: The matching student, or None if not found.
    """
    for student in students:
        if student["id"] == target_id:
            return student
    return None


def linear_search_by_name(students: List[dict], query: str) -> List[dict]:
    """
    Case-insensitive substring search across all student names.
    Returns ALL records whose name contains the query string.

    Args:
        students (list): List of student dictionaries.
        query    (str):  The name fragment to search for.

    Returns:
        list: All matching student records (may be empty).
    """
    query_lower = query.strip().lower()
    return [s for s in students if query_lower in s["name"].lower()]


def linear_search_by_course(students: List[dict], query: str) -> List[dict]:
    """
    Case-insensitive substring search across all student courses.

    Args:
        students (list): List of student dictionaries.
        query    (str):  Course name fragment to search for.

    Returns:
        list: All matching student records (may be empty).
    """
    query_lower = query.strip().lower()
    return [s for s in students if query_lower in s["course"].lower()]


# ---------------------------------------------------------------------------
# Binary Search  — O(log n), requires the list to be sorted by ID
# ---------------------------------------------------------------------------

def binary_search_by_id(sorted_students: List[dict], target_id: int) -> Optional[dict]:
    """
    Efficient binary search on a list already sorted by student ID.

    Algorithm:
        1. Set low = 0, high = len - 1
        2. Compute mid = (low + high) // 2
        3. Compare students[mid]["id"] to target_id
        4. Narrow the search window and repeat until found or exhausted.

    Args:
        sorted_students (list): Student list sorted ascending by "id".
        target_id       (int):  The ID to locate.

    Returns:
        dict | None: The matching student, or None if not found.
    """
    low  = 0
    high = len(sorted_students) - 1

    while low <= high:
        mid        = (low + high) // 2
        mid_id     = sorted_students[mid]["id"]

        if mid_id == target_id:
            return sorted_students[mid]
        elif mid_id < target_id:
            low = mid + 1
        else:
            high = mid - 1

    return None


def binary_search_by_name(sorted_students: List[dict], target_name: str) -> Optional[dict]:
    """
    Binary search on a list sorted alphabetically by "name".
    Uses exact (case-insensitive) comparison — not substring.

    Args:
        sorted_students (list): Student list sorted ascending by "name" (A→Z).
        target_name     (str):  The full name to locate.

    Returns:
        dict | None: The matching student, or None if not found.
    """
    low         = 0
    high        = len(sorted_students) - 1
    target_norm = target_name.strip().lower()

    while low <= high:
        mid      = (low + high) // 2
        mid_name = sorted_students[mid]["name"].lower()

        if mid_name == target_norm:
            return sorted_students[mid]
        elif mid_name < target_norm:
            low = mid + 1
        else:
            high = mid - 1

    return None
