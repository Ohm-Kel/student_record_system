"""
algorithms/sort.py
------------------
Provides three classic sorting algorithms over a list of student dictionaries.
All functions are non-destructive — they return a new sorted list and never
mutate the original.

Supported sort fields:  "name", "cwa", "id", "course"
Supported order:        "asc" (default) | "desc"
"""

from typing import List


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _key(student: dict, field: str):
    """Return a normalised comparison key for a given field."""
    value = student.get(field, "")
    if isinstance(value, str):
        return value.lower()   # case-insensitive string comparison
    return value               # numeric fields (id, cwa) compared directly


def _apply_order(lst: List[dict], order: str) -> List[dict]:
    """Reverse list in-place for descending order, then return it."""
    if order.lower() == "desc":
        lst.reverse()
    return lst


# ---------------------------------------------------------------------------
# Bubble Sort  — O(n²)  |  Educational classic, simple swap-based approach
# ---------------------------------------------------------------------------

def bubble_sort(students: List[dict], field: str = "name",
                order: str = "asc") -> List[dict]:
    """
    Sort students using the Bubble Sort algorithm.

    For each pass, adjacent elements are compared and swapped if out of order.
    Largest elements 'bubble' toward the end with each pass.
    An early-exit optimisation stops the algorithm if no swaps occur.

    Args:
        students (list): List of student dictionaries.
        field    (str):  Field to sort by ("name", "cwa", "id", "course").
        order    (str):  "asc" for ascending, "desc" for descending.

    Returns:
        list: New sorted list (original is not modified).
    """
    arr = list(students)          # shallow copy — do not mutate the original
    n   = len(arr)

    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if _key(arr[j], field) > _key(arr[j + 1], field):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:           # already sorted — early exit
            break

    return _apply_order(arr, order)


# ---------------------------------------------------------------------------
# Insertion Sort  — O(n²) worst / O(n) best  |  Efficient for small datasets
# ---------------------------------------------------------------------------

def insertion_sort(students: List[dict], field: str = "name",
                   order: str = "asc") -> List[dict]:
    """
    Sort students using the Insertion Sort algorithm.

    Builds the sorted list one element at a time by picking each element
    and inserting it into its correct position in the already-sorted portion.

    Args:
        students (list): List of student dictionaries.
        field    (str):  Field to sort by.
        order    (str):  "asc" or "desc".

    Returns:
        list: New sorted list.
    """
    arr = list(students)
    n   = len(arr)

    for i in range(1, n):
        key_item = arr[i]
        j        = i - 1

        while j >= 0 and _key(arr[j], field) > _key(key_item, field):
            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = key_item

    return _apply_order(arr, order)


# ---------------------------------------------------------------------------
# Merge Sort  — O(n log n)  |  Recommended for large or real-world datasets
# ---------------------------------------------------------------------------

def merge_sort(students: List[dict], field: str = "name",
               order: str = "asc") -> List[dict]:
    """
    Sort students using the Merge Sort algorithm (divide-and-conquer).

    Recursively splits the list into halves until each sub-list has one
    element, then merges them back together in sorted order.

    Args:
        students (list): List of student dictionaries.
        field    (str):  Field to sort by.
        order    (str):  "asc" or "desc".

    Returns:
        list: New sorted list.
    """
    arr = list(students)

    def _merge(left: List[dict], right: List[dict]) -> List[dict]:
        result = []
        i = j  = 0

        while i < len(left) and j < len(right):
            if _key(left[i], field) <= _key(right[j], field):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def _split(lst: List[dict]) -> List[dict]:
        if len(lst) <= 1:
            return lst
        mid   = len(lst) // 2
        left  = _split(lst[:mid])
        right = _split(lst[mid:])
        return _merge(left, right)

    sorted_arr = _split(arr)
    return _apply_order(sorted_arr, order)


# ---------------------------------------------------------------------------
# Algorithm Dispatcher  — used by service layer for user-driven choice
# ---------------------------------------------------------------------------

SORT_ALGORITHMS = {
    "1": ("Bubble Sort",     bubble_sort),
    "2": ("Insertion Sort",  insertion_sort),
    "3": ("Merge Sort",      merge_sort),
}


def sort_students(students: List[dict], algorithm: str = "3",
                  field: str = "cwa", order: str = "asc") -> List[dict]:
    """
    Dispatch to the selected sorting algorithm by choice key.

    Args:
        students  (list): List of student dictionaries.
        algorithm (str):  "1" Bubble | "2" Insertion | "3" Merge (default).
        field     (str):  Sort field.
        order     (str):  "asc" or "desc".

    Returns:
        list: Sorted list of student dictionaries.

    Raises:
        KeyError: If an invalid algorithm key is provided.
    """
    if algorithm not in SORT_ALGORITHMS:
        raise KeyError(
            f"Invalid algorithm key '{algorithm}'. "
            f"Choose from: {list(SORT_ALGORITHMS.keys())}"
        )
    _, sort_fn = SORT_ALGORITHMS[algorithm]
    return sort_fn(students, field=field, order=order)
