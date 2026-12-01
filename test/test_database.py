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


# 1. Add task
def test_add_task(test_db):
    result = db.add_task("Learn MCP")

    assert result == "Task added: Learn MCP"

    tasks = db.list_tasks()

    assert len(tasks) == 1
    assert tasks[0][1] == "Learn MCP"
    assert tasks[0][3] == "Medium"
    assert tasks[0][4] is None


# 2. Empty task validation
def test_empty_task(test_db):
    result = db.add_task("   ")

    assert result == "Error: Task title cannot be empty."
    assert db.list_tasks() == []


# 3. High priority task
def test_high_priority_task(test_db):
    db.add_task("Learn MCP security", priority="High")

    tasks = db.list_tasks()

    assert tasks[0][3] == "High"


# 4. Low priority task
def test_low_priority_task(test_db):
    db.add_task("Read Python", priority="Low")

    tasks = db.list_tasks()

    assert tasks[0][3] == "Low"


# 5. Invalid priority
def test_invalid_priority(test_db):
    result = db.add_task("Learn MCP", priority="Urgent")

    assert result == "Error: Priority must be Low, Medium, or High."
    assert db.list_tasks() == []


# 6. Due date task
def test_due_date_task(test_db):
    db.add_task(
        "Learn MCP",
        priority="High",
        due_date="2026-12-05"
    )

    tasks = db.list_tasks()

    assert tasks[0][3] == "High"
    assert tasks[0][4] == "2026-12-05"


# 7. Invalid due date
def test_invalid_due_date(test_db):
    result = db.add_task(
        "Learn MCP",
        due_date="invalid-date"
    )

    assert result == "Error: Due date must be YYYY-MM-DD."
    assert db.list_tasks() == []


# 8. Complete task
def test_complete_task(test_db):
    db.add_task("Learn Python")

    result = db.complete_task(1)

    assert result == "Task 1 marked as completed."

    tasks = db.list_tasks()

    assert tasks[0][2] == 1


# 9. Complete invalid task
def test_complete_invalid_task(test_db):
    result = db.complete_task(999)

    assert result == "Error: Task 999 not found."


# 10. Delete task
def test_delete_task(test_db):
    db.add_task("Delete me")

    result = db.delete_task(1)

    assert result == "Task 1 deleted."
    assert db.list_tasks() == []


# 11. Delete invalid task
def test_delete_invalid_task(test_db):
    result = db.delete_task(999)

    assert result == "Error: Task 999 not found."