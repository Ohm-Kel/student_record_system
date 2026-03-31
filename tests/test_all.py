"""
tests/test_all.py
-----------------
Comprehensive unit tests for the Student Record Management System.

Covers:
    - Model validation (student.py)
    - Search algorithms (search.py)
    - Sort algorithms (sort.py)
    - Service layer CRUD (student_service.py)
    - File handler I/O (file_handler.py)

Run with:
    pytest tests/test_all.py -v
"""

import sys
import os
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from models.student import (
    create_student, validate_id, validate_name, validate_course, validate_cwa,
    student_to_row, display_student,
)
from algorithms.search import (
    linear_search_by_id, linear_search_by_name, linear_search_by_course,
    binary_search_by_id, binary_search_by_name,
)
from algorithms.sort import bubble_sort, insertion_sort, merge_sort, sort_students
import services.student_service as svc
from storage.file_handler import load_records, save_records, export_to_csv


# ===================================================================
# Fixtures
# ===================================================================

@pytest.fixture
def sample_students():
    return [
        {"id": 3, "name": "Charlie Brown", "course": "Mathematics", "cwa": 72.50},
        {"id": 1, "name": "Alice Johnson", "course": "Computer Science", "cwa": 91.00},
        {"id": 2, "name": "Bob Smith", "course": "Engineering", "cwa": 45.30},
        {"id": 5, "name": "Eve Williams", "course": "Computer Science", "cwa": 58.00},
        {"id": 4, "name": "Diana Prince", "course": "Data Science", "cwa": 85.75},
    ]


@pytest.fixture(autouse=True)
def reset_service(tmp_path):
    """Reset the service store before each test and use a temp data file."""
    svc._store.clear()
    import storage.file_handler as fh
    original_path = fh.DATA_FILE
    fh.DATA_FILE = str(tmp_path / "test_data.json")
    yield
    svc._store.clear()
    fh.DATA_FILE = original_path


# ===================================================================
# Model Validation Tests
# ===================================================================

class TestValidateId:
    def test_valid_positive_int(self):
        assert validate_id(1) == 1
        assert validate_id(999) == 999

    def test_valid_string_number(self):
        assert validate_id("42") == 42

    def test_rejects_zero(self):
        with pytest.raises(ValueError, match="positive"):
            validate_id(0)

    def test_rejects_negative(self):
        with pytest.raises(ValueError, match="positive"):
            validate_id(-5)

    def test_rejects_non_numeric(self):
        with pytest.raises(ValueError, match="whole number"):
            validate_id("abc")

    def test_rejects_none(self):
        with pytest.raises(ValueError):
            validate_id(None)

    def test_rejects_float_string(self):
        with pytest.raises(ValueError):
            validate_id("3.5")


class TestValidateName:
    def test_valid_name(self):
        assert validate_name("Alice") == "Alice"

    def test_strips_whitespace(self):
        assert validate_name("  Bob  ") == "Bob"

    def test_rejects_empty_string(self):
        with pytest.raises(ValueError, match="non-empty"):
            validate_name("")

    def test_rejects_whitespace_only(self):
        with pytest.raises(ValueError, match="non-empty"):
            validate_name("   ")

    def test_rejects_non_string(self):
        with pytest.raises(ValueError):
            validate_name(123)


class TestValidateCourse:
    def test_valid_course(self):
        assert validate_course("Computer Science") == "Computer Science"

    def test_strips_whitespace(self):
        assert validate_course(" Engineering ") == "Engineering"

    def test_rejects_empty(self):
        with pytest.raises(ValueError, match="non-empty"):
            validate_course("")

    def test_rejects_non_string(self):
        with pytest.raises(ValueError):
            validate_course(None)


class TestValidateCwa:
    def test_valid_cwa(self):
        assert validate_cwa(75.5) == 75.5

    def test_boundary_zero(self):
        assert validate_cwa(0) == 0.0

    def test_boundary_hundred(self):
        assert validate_cwa(100) == 100.0

    def test_string_number(self):
        assert validate_cwa("85.25") == 85.25

    def test_rounds_to_two_decimals(self):
        assert validate_cwa(72.555) == 72.56

    def test_rejects_below_zero(self):
        with pytest.raises(ValueError, match="between"):
            validate_cwa(-1)

    def test_rejects_above_hundred(self):
        with pytest.raises(ValueError, match="between"):
            validate_cwa(100.01)

    def test_rejects_non_numeric(self):
        with pytest.raises(ValueError, match="number"):
            validate_cwa("abc")


class TestCreateStudent:
    def test_creates_valid_student(self):
        s = create_student(1, "Alice", "CS", 90.0)
        assert s == {"id": 1, "name": "Alice", "course": "CS", "cwa": 90.0}

    def test_strips_whitespace(self):
        s = create_student(1, "  Alice  ", "  CS  ", 90.0)
        assert s["name"] == "Alice"
        assert s["course"] == "CS"

    def test_rejects_invalid_id(self):
        with pytest.raises(ValueError):
            create_student(-1, "Alice", "CS", 90.0)

    def test_rejects_invalid_cwa(self):
        with pytest.raises(ValueError):
            create_student(1, "Alice", "CS", 150.0)

    def test_rejects_empty_name(self):
        with pytest.raises(ValueError):
            create_student(1, "", "CS", 90.0)


class TestStudentHelpers:
    def test_student_to_row(self):
        s = {"id": 1, "name": "Alice", "course": "CS", "cwa": 90.5}
        row = student_to_row(s)
        assert row == (1, "Alice", "CS", "90.50")

    def test_display_student(self):
        s = {"id": 1, "name": "Alice", "course": "CS", "cwa": 90.5}
        text = display_student(s)
        assert "Alice" in text
        assert "CS" in text
        assert "90.50" in text


# ===================================================================
# Search Algorithm Tests
# ===================================================================

class TestLinearSearchById:
    def test_finds_existing(self, sample_students):
        result = linear_search_by_id(sample_students, 1)
        assert result is not None
        assert result["name"] == "Alice Johnson"

    def test_returns_none_for_missing(self, sample_students):
        assert linear_search_by_id(sample_students, 999) is None

    def test_empty_list(self):
        assert linear_search_by_id([], 1) is None


class TestLinearSearchByName:
    def test_finds_substring(self, sample_students):
        results = linear_search_by_name(sample_students, "ali")
        assert len(results) == 1
        assert results[0]["name"] == "Alice Johnson"

    def test_case_insensitive(self, sample_students):
        results = linear_search_by_name(sample_students, "BOB")
        assert len(results) == 1

    def test_multiple_matches(self, sample_students):
        results = linear_search_by_name(sample_students, "i")
        assert len(results) >= 2

    def test_no_match(self, sample_students):
        results = linear_search_by_name(sample_students, "Zzzz")
        assert results == []

    def test_empty_list(self):
        assert linear_search_by_name([], "test") == []


class TestLinearSearchByCourse:
    def test_finds_substring(self, sample_students):
        results = linear_search_by_course(sample_students, "Computer")
        assert len(results) == 2

    def test_case_insensitive(self, sample_students):
        results = linear_search_by_course(sample_students, "MATH")
        assert len(results) == 1

    def test_no_match(self, sample_students):
        assert linear_search_by_course(sample_students, "Art") == []


class TestBinarySearchById:
    def test_finds_existing(self):
        sorted_students = [
            {"id": 1, "name": "A", "course": "X", "cwa": 80},
            {"id": 2, "name": "B", "course": "X", "cwa": 70},
            {"id": 3, "name": "C", "course": "X", "cwa": 60},
        ]
        result = binary_search_by_id(sorted_students, 2)
        assert result is not None
        assert result["name"] == "B"

    def test_returns_none_for_missing(self):
        sorted_students = [
            {"id": 1, "name": "A", "course": "X", "cwa": 80},
        ]
        assert binary_search_by_id(sorted_students, 99) is None

    def test_empty_list(self):
        assert binary_search_by_id([], 1) is None

    def test_single_element_found(self):
        result = binary_search_by_id([{"id": 5, "name": "E", "course": "X", "cwa": 50}], 5)
        assert result["id"] == 5

    def test_single_element_not_found(self):
        assert binary_search_by_id([{"id": 5, "name": "E", "course": "X", "cwa": 50}], 3) is None


class TestBinarySearchByName:
    def test_finds_exact_match(self):
        sorted_students = [
            {"id": 1, "name": "Alice", "course": "X", "cwa": 80},
            {"id": 2, "name": "Bob", "course": "X", "cwa": 70},
            {"id": 3, "name": "Charlie", "course": "X", "cwa": 60},
        ]
        result = binary_search_by_name(sorted_students, "Bob")
        assert result is not None
        assert result["id"] == 2

    def test_case_insensitive(self):
        sorted_students = [
            {"id": 1, "name": "Alice", "course": "X", "cwa": 80},
        ]
        result = binary_search_by_name(sorted_students, "ALICE")
        assert result is not None

    def test_not_found(self):
        sorted_students = [
            {"id": 1, "name": "Alice", "course": "X", "cwa": 80},
        ]
        assert binary_search_by_name(sorted_students, "Zara") is None


# ===================================================================
# Sort Algorithm Tests
# ===================================================================

class TestBubbleSort:
    def test_sort_by_cwa_asc(self, sample_students):
        result = bubble_sort(sample_students, field="cwa", order="asc")
        cwas = [s["cwa"] for s in result]
        assert cwas == sorted(cwas)

    def test_sort_by_cwa_desc(self, sample_students):
        result = bubble_sort(sample_students, field="cwa", order="desc")
        cwas = [s["cwa"] for s in result]
        assert cwas == sorted(cwas, reverse=True)

    def test_sort_by_name(self, sample_students):
        result = bubble_sort(sample_students, field="name", order="asc")
        names = [s["name"].lower() for s in result]
        assert names == sorted(names)

    def test_does_not_mutate_original(self, sample_students):
        original = [s.copy() for s in sample_students]
        bubble_sort(sample_students, field="cwa")
        assert sample_students == original

    def test_empty_list(self):
        assert bubble_sort([], field="cwa") == []

    def test_single_element(self):
        single = [{"id": 1, "name": "A", "course": "X", "cwa": 50}]
        assert bubble_sort(single, field="cwa") == single


class TestInsertionSort:
    def test_sort_by_cwa_asc(self, sample_students):
        result = insertion_sort(sample_students, field="cwa", order="asc")
        cwas = [s["cwa"] for s in result]
        assert cwas == sorted(cwas)

    def test_sort_by_id_desc(self, sample_students):
        result = insertion_sort(sample_students, field="id", order="desc")
        ids = [s["id"] for s in result]
        assert ids == sorted(ids, reverse=True)

    def test_does_not_mutate_original(self, sample_students):
        original = [s.copy() for s in sample_students]
        insertion_sort(sample_students, field="name")
        assert sample_students == original

    def test_empty_list(self):
        assert insertion_sort([], field="name") == []


class TestMergeSort:
    def test_sort_by_cwa_asc(self, sample_students):
        result = merge_sort(sample_students, field="cwa", order="asc")
        cwas = [s["cwa"] for s in result]
        assert cwas == sorted(cwas)

    def test_sort_by_name_desc(self, sample_students):
        result = merge_sort(sample_students, field="name", order="desc")
        names = [s["name"].lower() for s in result]
        assert names == sorted(names, reverse=True)

    def test_sort_by_course(self, sample_students):
        result = merge_sort(sample_students, field="course", order="asc")
        courses = [s["course"].lower() for s in result]
        assert courses == sorted(courses)

    def test_does_not_mutate_original(self, sample_students):
        original = [s.copy() for s in sample_students]
        merge_sort(sample_students, field="cwa")
        assert sample_students == original

    def test_empty_list(self):
        assert merge_sort([], field="id") == []


class TestSortDispatcher:
    def test_bubble_key(self, sample_students):
        result = sort_students(sample_students, algorithm="1", field="cwa", order="asc")
        cwas = [s["cwa"] for s in result]
        assert cwas == sorted(cwas)

    def test_insertion_key(self, sample_students):
        result = sort_students(sample_students, algorithm="2", field="name", order="asc")
        names = [s["name"].lower() for s in result]
        assert names == sorted(names)

    def test_merge_key(self, sample_students):
        result = sort_students(sample_students, algorithm="3", field="id", order="desc")
        ids = [s["id"] for s in result]
        assert ids == sorted(ids, reverse=True)

    def test_invalid_algorithm_key(self, sample_students):
        with pytest.raises(KeyError, match="Invalid algorithm"):
            sort_students(sample_students, algorithm="9")

    def test_all_algorithms_same_result(self, sample_students):
        r1 = sort_students(sample_students, algorithm="1", field="cwa", order="asc")
        r2 = sort_students(sample_students, algorithm="2", field="cwa", order="asc")
        r3 = sort_students(sample_students, algorithm="3", field="cwa", order="asc")
        assert [s["id"] for s in r1] == [s["id"] for s in r2] == [s["id"] for s in r3]


# ===================================================================
# Service Layer Tests (CRUD)
# ===================================================================

class TestServiceAdd:
    def test_add_valid_student(self):
        ok, msg = svc.add_student(1, "Alice", "CS", 90.0)
        assert ok is True
        assert "added" in msg.lower()

    def test_rejects_duplicate_id(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, msg = svc.add_student(1, "Bob", "Math", 80.0)
        assert ok is False
        assert "already exists" in msg.lower()

    def test_rejects_invalid_id(self):
        ok, msg = svc.add_student(-1, "Alice", "CS", 90.0)
        assert ok is False

    def test_rejects_invalid_cwa(self):
        ok, msg = svc.add_student(1, "Alice", "CS", 150.0)
        assert ok is False

    def test_rejects_empty_name(self):
        ok, msg = svc.add_student(1, "", "CS", 90.0)
        assert ok is False


class TestServiceRead:
    def test_get_all_empty(self):
        assert svc.get_all_students() == []

    def test_get_all_after_add(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        svc.add_student(2, "Bob", "Math", 80.0)
        students = svc.get_all_students()
        assert len(students) == 2

    def test_get_by_id_found(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        s = svc.get_student_by_id(1)
        assert s is not None
        assert s["name"] == "Alice"

    def test_get_by_id_not_found(self):
        assert svc.get_student_by_id(999) is None

    def test_get_by_id_invalid(self):
        assert svc.get_student_by_id("abc") is None


class TestServiceUpdate:
    def test_update_name(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, msg = svc.update_student(1, name="Alicia")
        assert ok is True
        assert svc.get_student_by_id(1)["name"] == "Alicia"

    def test_update_cwa(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, _ = svc.update_student(1, cwa=95.5)
        assert ok is True
        assert svc.get_student_by_id(1)["cwa"] == 95.5

    def test_update_multiple_fields(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, _ = svc.update_student(1, name="Bob", course="Math", cwa=75.0)
        assert ok is True
        s = svc.get_student_by_id(1)
        assert s["name"] == "Bob"
        assert s["course"] == "Math"
        assert s["cwa"] == 75.0

    def test_update_nonexistent(self):
        ok, msg = svc.update_student(999, name="Ghost")
        assert ok is False
        assert "no student" in msg.lower()

    def test_update_invalid_cwa(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, msg = svc.update_student(1, cwa=200.0)
        assert ok is False
        assert svc.get_student_by_id(1)["cwa"] == 90.0


class TestServiceDelete:
    def test_delete_existing(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        ok, msg = svc.delete_student(1)
        assert ok is True
        assert "deleted" in msg.lower()
        assert svc.get_student_by_id(1) is None

    def test_delete_nonexistent(self):
        ok, msg = svc.delete_student(999)
        assert ok is False

    def test_delete_all(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        svc.add_student(2, "Bob", "Math", 80.0)
        ok, msg = svc.delete_all_students()
        assert ok is True
        assert svc.get_all_students() == []


class TestServiceSearch:
    def test_linear_search_name(self):
        svc.add_student(1, "Alice Johnson", "CS", 90.0)
        svc.add_student(2, "Bob Smith", "Math", 80.0)
        results = svc.search("alice", method="linear", field="name")
        assert len(results) == 1
        assert results[0]["id"] == 1

    def test_linear_search_id(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        results = svc.search("1", method="linear", field="id")
        assert len(results) == 1

    def test_linear_search_course(self):
        svc.add_student(1, "Alice", "Computer Science", 90.0)
        results = svc.search("Computer", method="linear", field="course")
        assert len(results) == 1

    def test_binary_search_id(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        svc.add_student(2, "Bob", "Math", 80.0)
        results = svc.search("2", method="binary", field="id")
        assert len(results) == 1
        assert results[0]["name"] == "Bob"

    def test_binary_search_name(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        results = svc.search("Alice", method="binary", field="name")
        assert len(results) == 1

    def test_search_no_results(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        results = svc.search("Zzz", method="linear", field="name")
        assert results == []

    def test_search_invalid_id_returns_empty(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        results = svc.search("abc", method="linear", field="id")
        assert results == []

    def test_binary_search_invalid_id_returns_empty(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        results = svc.search("abc", method="binary", field="id")
        assert results == []


class TestServiceSort:
    def test_sort_by_cwa(self):
        svc.add_student(1, "Alice", "CS", 60.0)
        svc.add_student(2, "Bob", "Math", 90.0)
        svc.add_student(3, "Charlie", "Eng", 75.0)
        result = svc.sort(algorithm="3", field="cwa", order="desc")
        assert result[0]["id"] == 2
        assert result[2]["id"] == 1

    def test_sort_by_name(self):
        svc.add_student(1, "Charlie", "CS", 60.0)
        svc.add_student(2, "Alice", "Math", 90.0)
        result = svc.sort(algorithm="1", field="name", order="asc")
        assert result[0]["name"] == "Alice"


class TestServiceStatistics:
    def test_empty_stats(self):
        stats = svc.get_statistics()
        assert stats["count"] == 0
        assert stats["average_cwa"] is None

    def test_stats_with_records(self):
        svc.add_student(1, "Alice", "CS", 90.0)
        svc.add_student(2, "Bob", "Math", 40.0)
        svc.add_student(3, "Charlie", "Eng", 60.0)
        stats = svc.get_statistics()
        assert stats["count"] == 3
        assert stats["highest_cwa"] == 90.0
        assert stats["lowest_cwa"] == 40.0
        assert stats["average_cwa"] == 63.33
        assert stats["failing_count"] == 1
        assert stats["top_student"]["name"] == "Alice"


# ===================================================================
# File Handler Tests
# ===================================================================

class TestFileHandler:
    def test_save_and_load(self, tmp_path):
        import storage.file_handler as fh
        fh.DATA_FILE = str(tmp_path / "test.json")
        records = [
            {"id": 1, "name": "Alice", "course": "CS", "cwa": 90.0},
            {"id": 2, "name": "Bob", "course": "Math", "cwa": 80.0},
        ]
        assert save_records(records) is True
        loaded = load_records()
        assert len(loaded) == 2
        assert loaded[0]["name"] == "Alice"

    def test_load_missing_file(self, tmp_path):
        import storage.file_handler as fh
        fh.DATA_FILE = str(tmp_path / "nonexistent.json")
        assert load_records() == []

    def test_load_empty_file(self, tmp_path):
        import storage.file_handler as fh
        path = tmp_path / "empty.json"
        path.write_text("")
        fh.DATA_FILE = str(path)
        assert load_records() == []

    def test_load_corrupt_json(self, tmp_path):
        import storage.file_handler as fh
        path = tmp_path / "bad.json"
        path.write_text("{invalid json!!")
        fh.DATA_FILE = str(path)
        assert load_records() == []

    def test_export_csv(self, tmp_path):
        import storage.file_handler as fh
        fh.DATA_FILE = str(tmp_path / "data.json")
        records = [{"id": 1, "name": "Alice", "course": "CS", "cwa": 90.0}]
        save_records(records)
        csv_path = str(tmp_path / "export.csv")
        assert export_to_csv(csv_path) is True
        with open(csv_path, "r") as f:
            content = f.read()
        assert "Alice" in content
        assert "CS" in content

    def test_export_csv_empty(self, tmp_path):
        import storage.file_handler as fh
        fh.DATA_FILE = str(tmp_path / "empty.json")
        save_records([])
        csv_path = str(tmp_path / "empty.csv")
        assert export_to_csv(csv_path) is False
