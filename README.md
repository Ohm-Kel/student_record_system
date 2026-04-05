# Student Record Management System

**COE 363 — Project**

A Python application to store, search, update, and delete student academic records. It uses a **dictionary** (in-memory hash table keyed by student ID) and **lists** (record collections passed to search and sort routines). Data is persisted to `data.json`.

**Interfaces:** console (CLI), desktop (Tkinter), and web (Streamlit). Run `python main.py` and choose a mode, or use the flags below.

---

## Course requirements (mapping)

| Requirement | Implementation |
|-------------|----------------|
| List / array | Lists of student records; algorithms operate on lists |
| Dictionary | `_store` maps `student_id → record` |
| Linear search | `algorithms/search.py` |
| Binary search | `algorithms/search.py` |
| Bubble, insertion, merge sort | `algorithms/sort.py` |
| Add (ID, name, course, average) | `models/student.py`, `services/student_service.py` |
| Update / delete | Service layer + all interfaces |
| Search by ID or name | Service `search()` + CLI/GUI/Web |
| Sort by name or average | Service `sort()` + all interfaces |
| Display all records | All interfaces |

---

## Features

| Feature | CLI | GUI | Web |
|---------|:---:|:---:|:---:|
| Add / edit / delete student | ✓ | ✓ | ✓ |
| Linear search | ✓ | ✓ | ✓ |
| Binary search | ✓ | — | ✓ |
| Bubble / insertion / merge sort | ✓ | ✓ | ✓ |
| Statistics & export | ✓ | ✓ | ✓ |
| Dashboard & charts | — | — | ✓ |

---

## Requirements

- Python 3.10+
- Dependencies: `pip install -r requirements.txt`  
  (`tkinter` is usually bundled with Python — needed for GUI only.)

---

## Installation

```bash
pip install -r requirements.txt
```

---

## How to run

```bash
python main.py          # choose interface (console / GUI / web)
python main.py --cli    # console only
python main.py --gui     # desktop window
python main.py --web    # browser (Streamlit)
```

Web mode: open the URL shown in the terminal (typically `http://localhost:8501`).

---

## Tests

```bash
pytest tests/test_all.py -v
```

---

## Project layout

```
student_record_system/
├── main.py                 # Entry point
├── data.json               # Saved records
├── requirements.txt
├── models/student.py       # Record shape & validation
├── algorithms/             # search.py, sort.py
├── services/student_service.py
├── storage/file_handler.py
├── interfaces/             # cli.py, gui.py, web.py
├── tests/test_all.py
└── .streamlit/config.toml  # Web theme (optional)
```

---

## Record fields

| Field   | Type  | Notes        |
|---------|-------|--------------|
| id      | int   | Unique, > 0  |
| name    | str   | Non-empty    |
| course  | str   | Non-empty    |
| cwa     | float | 0.0 – 100.0 (academic average) |

In `data.json` each record is a JSON object with keys `id`, `name`, `course`, `cwa`.

---

## Algorithms (summary)

**Search:** linear scan; binary search on sorted data (by ID or exact name).

**Sort:** bubble, insertion, or merge — user-selectable, by name, average (cwa), ID, or course.

---

## Desktop GUI shortcuts

| Key | Action |
|-----|--------|
| Ctrl+N | Add student |
| Ctrl+F | Focus search |
| Delete | Delete selected |
| Double-click row | Edit |
| Column header | Sort column |

---

## Repository

https://github.com/Ohm-Kel/student_record_system
