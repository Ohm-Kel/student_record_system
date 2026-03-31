"""
interfaces/cli.py
-----------------
Full menu-driven console interface for the Student Record System.
All interactions, prompts, and formatted output are handled here.
No business logic is written in this file — everything goes through
the service layer.
"""

import os
import sys

import services.student_service as svc
from algorithms.sort import SORT_ALGORITHMS
from models.student  import display_student

# ---------------------------------------------------------------------------
# Terminal Styling Helpers (pure ANSI — no external library needed)
# ---------------------------------------------------------------------------

RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
WHITE  = "\033[97m"
DIM    = "\033[2m"


def _c(text: str, *codes: str) -> str:
    """Apply one or more ANSI colour codes to a string."""
    return "".join(codes) + text + RESET


def _clear():
    """Clear the terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def _separator(char: str = "─", width: int = 70) -> str:
    return _c(char * width, DIM)


def _header(title: str):
    _clear()
    print()
    print(_separator("═"))
    print(_c(f"  🎓  {title}", BOLD, CYAN))
    print(_separator("═"))
    print()


def _success(msg: str):
    print(f"\n  {_c('✔', GREEN, BOLD)}  {_c(msg, GREEN)}\n")


def _error(msg: str):
    print(f"\n  {_c('✘', RED, BOLD)}  {_c(msg, RED)}\n")


def _info(msg: str):
    print(f"\n  {_c('ℹ', CYAN, BOLD)}  {_c(msg, CYAN)}\n")


def _prompt(label: str, optional: bool = False) -> str:
    suffix = _c(" (optional, press Enter to skip)", DIM) if optional else ""
    return input(f"  {_c('›', YELLOW, BOLD)} {label}{suffix}: ").strip()


def _confirm(question: str) -> bool:
    ans = input(f"  {_c('?', YELLOW, BOLD)} {question} {_c('[y/N]', DIM)}: ").strip().lower()
    return ans in ("y", "yes")


def _press_enter():
    input(f"\n  {_c('Press Enter to continue...', DIM)}")


# ---------------------------------------------------------------------------
# Display Helpers
# ---------------------------------------------------------------------------

def _print_table(students: list, title: str = ""):
    if not students:
        _info("No records to display.")
        return

    if title:
        print(_c(f"\n  {title}", BOLD, YELLOW))

    col_id     = 6
    col_name   = 26
    col_course = 30
    col_cwa    = 8

    # Header row
    header = (
        f"  {'ID':<{col_id}} "
        f"{'Name':<{col_name}} "
        f"{'Course':<{col_course}} "
        f"{'CWA':>{col_cwa}}"
    )
    print(_c(header, BOLD, WHITE))
    print(_separator())

    for s in students:
        cwa_val  = s["cwa"]
        cwa_col  = GREEN if cwa_val >= 60 else (YELLOW if cwa_val >= 50 else RED)
        cwa_str  = f"{cwa_val:.2f}"
        cwa_cell = f"{cwa_str:>{col_cwa}}"
        row = (
            f"  {str(s['id']):<{col_id}} "
            f"{s['name']:<{col_name}} "
            f"{s['course']:<{col_course}} "
            + _c(cwa_cell, cwa_col)
        )
        print(row)

    print(_separator())
    total_msg = f"Total: {len(students)} record(s)"
    print(f"  {_c(total_msg, DIM)}\n")


def _print_stats(stats: dict):
    if stats["count"] == 0:
        _info("No records available for statistics.")
        return

    tp = stats.get("top_student")
    print(_c("\n  📊  Class Statistics", BOLD, CYAN))
    print(_separator())
    print(f"  Total Students   : {_c(str(stats['count']), BOLD)}")
    high_str = f"{stats['highest_cwa']:.2f}"
    low_str  = f"{stats['lowest_cwa']:.2f}"
    avg_str  = f"{stats['average_cwa']:.2f}"
    
    print(f"  Highest CWA      : {_c(high_str, GREEN, BOLD)}")
    print(f"  Lowest CWA       : {_c(low_str, RED)}")
    print(f"  Average CWA      : {_c(avg_str, YELLOW)}")
    print(f"  Failing (<50)    : {_c(str(stats['failing_count']), RED)}")
    if tp:
        print(f"  Top Student      : {_c(tp['name'], GREEN, BOLD)} ({tp['cwa']:.2f})")
    print(_separator())


# ---------------------------------------------------------------------------
# Menu Screens
# ---------------------------------------------------------------------------

def _menu_main():
    _header("Student Record Management System")
    options = [
        ("1", "Add New Student"),
        ("2", "View All Students"),
        ("3", "Search for a Student"),
        ("4", "Update Student Record"),
        ("5", "Delete Student Record"),
        ("6", "Sort Students"),
        ("7", "Class Statistics"),
        ("8", "Export Records to CSV"),
        ("0", "Exit"),
    ]
    for key, label in options:
        marker = _c(f"  [{key}]", BOLD, CYAN)
        print(f"{marker} {label}")
    print()
    return _prompt("Choose an option")


# ---------------------------------------------------------------------------
# Feature Screens
# ---------------------------------------------------------------------------

def _screen_add():
    _header("Add New Student")
    try:
        sid    = _prompt("Student ID (number)")
        name   = _prompt("Full Name")
        course = _prompt("Programme / Course")
        cwa    = _prompt("CWA / GPA (0–100)")
    except KeyboardInterrupt:
        return

    ok, msg = svc.add_student(sid, name, course, cwa)
    _success(msg) if ok else _error(msg)
    _press_enter()


def _screen_view():
    _header("All Student Records")
    students = svc.get_all_students()
    _print_table(students, "All Registered Students")
    _press_enter()


def _screen_search():
    _header("Search Students")

    # Field
    print(_c("  Search by:", BOLD))
    print("  [1] Name (partial match)")
    print("  [2] Student ID")
    print("  [3] Course")
    print()
    field_choice = _prompt("Choose field")
    field_map    = {"1": "name", "2": "id", "3": "course"}
    field        = field_map.get(field_choice, "name")

    # Method
    print()
    print(_c("  Search algorithm:", BOLD))
    print("  [1] Linear Search  (works on any list)")
    print("  [2] Binary Search  (requires sorted data — exact match)")
    print()
    method_choice = _prompt("Choose method")
    method        = "binary" if method_choice == "2" else "linear"

    query = _prompt("Enter search query")
    if not query:
        _error("Search query cannot be empty.")
        _press_enter()
        return

    results = svc.search(query=query, method=method, field=field)
    label   = f'Results for "{query}" (field={field}, method={method})'
    _print_table(results, label)
    _press_enter()


def _screen_update():
    _header("Update Student Record")

    sid_str = _prompt("Enter Student ID to update")
    student = svc.get_student_by_id(sid_str)

    if not student:
        _error(f"No student found with ID: {sid_str}")
        _press_enter()
        return

    print()
    print(_c("  Current record:", BOLD, YELLOW))
    print(f"  {display_student(student)}")
    print()
    print(_c("  Leave a field blank to keep its current value.", DIM))
    print()

    try:
        name   = _prompt("New Name",   optional=True) or None
        course = _prompt("New Course", optional=True) or None
        cwa    = _prompt("New CWA",    optional=True) or None
    except KeyboardInterrupt:
        return

    if name is None and course is None and cwa is None:
        _info("No changes made.")
        _press_enter()
        return

    ok, msg = svc.update_student(sid_str, name=name, course=course, cwa=cwa)
    _success(msg) if ok else _error(msg)
    _press_enter()


def _screen_delete():
    _header("Delete Student Record")

    sid_str = _prompt("Enter Student ID to delete")
    student = svc.get_student_by_id(sid_str)

    if not student:
        _error(f"No student found with ID: {sid_str}")
        _press_enter()
        return

    print()
    print(_c("  About to delete:", BOLD, RED))
    print(f"  {display_student(student)}")
    print()

    if not _confirm("Are you sure you want to permanently delete this record?"):
        _info("Deletion cancelled.")
        _press_enter()
        return

    ok, msg = svc.delete_student(sid_str)
    _success(msg) if ok else _error(msg)
    _press_enter()


def _screen_sort():
    _header("Sort Students")

    # Algorithm choice
    print(_c("  Sorting Algorithm:", BOLD))
    for key, (name, _) in SORT_ALGORITHMS.items():
        suffix = _c("  ← Recommended", GREEN) if key == "3" else ""
        print(f"  [{key}] {name}{suffix}")
    print()
    algo = _prompt("Choose algorithm [1/2/3]") or "3"

    # Field
    print()
    print(_c("  Sort by:", BOLD))
    print("  [1] CWA / GPA")
    print("  [2] Name (A–Z)")
    print("  [3] ID")
    print("  [4] Course")
    print()
    field_map = {"1": "cwa", "2": "name", "3": "id", "4": "course"}
    field     = field_map.get(_prompt("Choose field [1-4]") or "1", "cwa")

    # Order
    print()
    print(_c("  Order:", BOLD))
    print("  [1] Ascending  ↑")
    print("  [2] Descending ↓")
    print()
    order = "desc" if _prompt("Choose order [1/2]") == "2" else "asc"

    try:
        sorted_students = svc.sort(algorithm=algo, field=field, order=order)
        algo_name, _    = SORT_ALGORITHMS.get(algo, ("Unknown", None))
        title = f"Sorted by '{field}' {order.upper()} using {algo_name}"
        print()
        _print_table(sorted_students, title)
    except (KeyError, Exception) as e:
        _error(str(e))

    _press_enter()


def _screen_stats():
    _header("Class Statistics")
    stats = svc.get_statistics()
    _print_stats(stats)

    # Also show top 5 performers
    if stats["count"] > 0:
        top5 = svc.sort(algorithm="3", field="cwa", order="desc")[:5]
        _print_table(top5, "🏆  Top 5 Students")

    _press_enter()


def _screen_export():
    _header("Export Records to CSV")
    path = _prompt("Enter export file path (e.g. records.csv)")
    if not path.endswith(".csv"):
        path += ".csv"

    ok, msg = svc.export_csv(path)
    _success(msg) if ok else _error(msg)
    _press_enter()


# ---------------------------------------------------------------------------
# Main CLI Loop
# ---------------------------------------------------------------------------

def run_cli():
    """Entry point for the console interface."""
    loaded = svc.initialise()
    _clear()
    print(_c(f"\n  ✔ Loaded {loaded} record(s) from storage.\n", DIM, GREEN))

    handlers = {
        "1": _screen_add,
        "2": _screen_view,
        "3": _screen_search,
        "4": _screen_update,
        "5": _screen_delete,
        "6": _screen_sort,
        "7": _screen_stats,
        "8": _screen_export,
    }

    while True:
        try:
            choice = _menu_main()
        except KeyboardInterrupt:
            choice = "0"

        if choice == "0":
            _clear()
            print(_c("\n  👋  Goodbye! All records have been saved.\n", CYAN, BOLD))
            sys.exit(0)

        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            _error(f"'{choice}' is not a valid option. Please try again.")
