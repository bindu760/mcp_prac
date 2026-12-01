
import pytest
import database as db
from pathlib import Path


@pytest.fixture
def test_db(monkeypatch):
    test_db_path = Path(__file__).parent / "test_tasks.db"

    if test_db_path.exists():
        test_db_path.unlink()

    monkeypatch.setattr(db, "DB_NAME", str(test_db_path))

    db.create_table()

    yield

    if test_db_path.exists():
        test_db_path.unlink()


def test_add_task(test_db):
    result = db.add_task("Learn MCP")

    assert result == "Task added: Learn MCP"

    tasks = db.list_tasks()

    assert len(tasks) == 1
    assert tasks[0][1] == "Learn MCP"


def test_empty_task(test_db):
    result = db.add_task("   ")

    assert result == "Error: Task title cannot be empty."

    assert db.list_tasks() == []


def test_complete_task(test_db):
    db.add_task("Learn Python")

    result = db.complete_task(1)

    assert result == "Task 1 marked as completed."

    tasks = db.list_tasks()

    assert tasks[0][2] == 1


def test_complete_invalid_task(test_db):
    result = db.complete_task(999)

    assert result == "Error: Task 999 not found."


def test_delete_task(test_db):
    db.add_task("Delete me")

    result = db.delete_task(1)

    assert result == "Task 1 deleted."

    assert db.list_tasks() == []


def test_delete_invalid_task(test_db):
    result = db.delete_task(999)

    assert result == "Error: Task 999 not found."
