"""
storage/file_handler.py
-----------------------
Handles all JSON-based persistence for the student record system.
- Loads records from data.json on startup.
- Saves records back to data.json after every mutation.
- Gracefully handles missing files and corrupt JSON.
"""

import json
import os
from typing import List

# ---------------------------------------------------------------------------
# Default path for the data file (relative to project root)
# ---------------------------------------------------------------------------
_DEFAULT_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),  # storage/
    "..",                                         # project root
    "data.json"
)
DATA_FILE = os.path.normpath(_DEFAULT_PATH)


# ---------------------------------------------------------------------------
# Core I/O Operations
# ---------------------------------------------------------------------------

def load_records() -> List[dict]:
    """
    Read all student records from the JSON data file.

    Returns:
        list: A list of student dictionaries, or an empty list if the file
              doesn't exist yet or is empty/corrupt.
    """
    if not os.path.exists(DATA_FILE):
        # First run — file doesn't exist yet; start fresh
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            data = json.loads(content)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, IOError) as exc:
        print(f"[WARNING] Could not read data file: {exc}. Starting fresh.")
        return []


def save_records(students: List[dict]) -> bool:
    """
    Persist all student records to the JSON data file (pretty-printed).

    Args:
        students (list): The complete list of student dictionaries to save.

    Returns:
        bool: True on success, False if an IO error occurred.
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(students, f, indent=4, ensure_ascii=False)
        return True
    except IOError as exc:
        print(f"[ERROR] Could not save data: {exc}")
        return False


# ---------------------------------------------------------------------------
# Convenience Helpers
# ---------------------------------------------------------------------------

def backup_records(backup_path: str) -> bool:
    """
    Write a copy of the current data file to a specified backup path.

    Args:
        backup_path (str): Absolute or relative path for the backup file.

    Returns:
        bool: True if the backup was written successfully.
    """
    records = load_records()
    try:
        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=4, ensure_ascii=False)
        return True
    except IOError as exc:
        print(f"[ERROR] Backup failed: {exc}")
        return False


def export_to_csv(csv_path: str) -> bool:
    """
    Export all records to a CSV file for use in Excel or other tools.

    Args:
        csv_path (str): Path for the output .csv file.

    Returns:
        bool: True if the export succeeded.
    """
    import csv
    records = load_records()
    if not records:
        print("[INFO] No records to export.")
        return False

    fieldnames = ["id", "name", "course", "cwa"]
    try:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)
        return True
    except IOError as exc:
        print(f"[ERROR] CSV export failed: {exc}")
        return False


def get_data_file_path() -> str:
    """Return the absolute path of the data file currently in use."""
    return DATA_FILE
