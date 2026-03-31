# Student Record Management System

## Overview
A professional, triple-interface academic record system built in Python.
Supports a rich console (CLI), a Tkinter desktop GUI, and a modern Streamlit web interface.

## Features
| Feature            | CLI | GUI | Web |
|--------------------|-----|-----|-----|
| Add Student        | ✅  | ✅  | ✅  |
| Edit Student       | ✅  | ✅  | ✅  |
| Delete Student     | ✅  | ✅  | ✅  |
| Search (Linear)    | ✅  | ✅  | ✅  |
| Search (Binary)    | ✅  | —   | ✅  |
| Sort (Bubble)      | ✅  | ✅  | ✅  |
| Sort (Insertion)   | ✅  | ✅  | ✅  |
| Sort (Merge)       | ✅  | ✅  | ✅  |
| CWA Statistics     | ✅  | ✅  | ✅  |
| Data Persistence   | ✅  | ✅  | ✅  |
| CSV Export         | ✅  | ✅  | ✅  |
| JSON Export        | —   | —   | ✅  |
| Dashboard & Charts | —   | —   | ✅  |
| Grade Breakdown    | —   | —   | ✅  |

## Requirements
- Python 3.10 or higher
- `tkinter` (included with most Python installations — needed for GUI mode only)
- `streamlit` (needed for Web mode only)

## Installation

```bash
pip install -r requirements.txt
```

## Running the App

```bash
# Interactive mode selector
python main.py

# Launch console directly
python main.py --cli

# Launch Tkinter GUI directly
python main.py --gui

# Launch Streamlit web interface
python main.py --web
```

## Project Structure
```
student_record_system/
│
├── models/
│   ├── __init__.py
│   └── student.py           # Student schema, factory, & validators
│
├── algorithms/
│   ├── __init__.py
│   ├── search.py            # Linear search & Binary search
│   └── sort.py              # Bubble, Insertion & Merge sort
│
├── services/
│   ├── __init__.py
│   └── student_service.py   # CRUD + algorithm orchestration (business logic)
│
├── storage/
│   ├── __init__.py
│   └── file_handler.py      # JSON persistence, backup & CSV export
│
├── interfaces/
│   ├── __init__.py
│   ├── cli.py               # Console menu interface
│   ├── gui.py               # Tkinter graphical interface
│   └── web.py               # Streamlit web interface
│
├── tests/
│   └── test_all.py          # Unit tests (pytest)
│
├── .streamlit/
│   └── config.toml          # Streamlit theme & server config
│
├── main.py                  # Application entry point
├── data.json                # Persistent data store (auto-managed, pre-populated)
├── requirements.txt         # Python dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Data Fields per Student
| Field    | Type   | Constraints      |
|----------|--------|------------------|
| id       | int    | Unique, positive  |
| name     | str    | Non-empty string  |
| course   | str    | Non-empty string  |
| cwa      | float  | 0.0 – 100.0       |

## Algorithm Details

### Searching
- **Linear Search** — Scans all records sequentially. Works on any unsorted list. Used for name substring matching.
- **Binary Search** — Divides the sorted list in half repeatedly for O(log n) performance. Requires the list to be sorted first (done automatically).

### Sorting
| Algorithm      | Best   | Average | Worst  | Use Case             |
|----------------|--------|---------|--------|----------------------|
| Bubble Sort    | O(n)   | O(n²)   | O(n²)  | Educational demo     |
| Insertion Sort | O(n)   | O(n²)   | O(n²)  | Nearly-sorted data   |
| Merge Sort     | O(n log n) | O(n log n) | O(n log n) | All cases (recommended) |

## Web Interface Features
The Streamlit web interface provides:
- **Dashboard** — Metric cards, CWA distribution bar chart, grade breakdown donut chart, and top 5 students
- **Interactive Data Table** — Sortable, filterable, with CWA colour-coding
- **Search** — Supports both linear and binary search with real-time results
- **Sort & Analyse** — Visual algorithm comparison with complexity info
- **Export** — One-click CSV and JSON downloads directly from the browser

## GUI Keyboard Shortcuts
```
Ctrl + N      →  Add new student
Ctrl + F      →  Focus search bar
Delete        →  Delete selected student
Double-click  →  Edit selected student
Column header →  Sort by that column
```

## CWA / Grade Bands
| CWA Range | Grade             | Colour |
|-----------|-------------------|--------|
| 70 – 100  | First Class       | Green  |
| 60 – 69   | Second Class Upper| Blue   |
| 50 – 59   | Second Class Lower| Yellow |
| 0  – 49   | Below Average     | Red    |
