import sqlite3
from contextlib import contextmanager
from datetime import date

DB_NAME = "tasks.db"

VALID_PRIORITIES = {"Low", "Medium", "High"}


def get_connection():
    return sqlite3.connect(DB_NAME)


@contextmanager
def db_connection():
    conn = get_connection()

    try:
        with conn:
            yield conn
    finally:
        conn.close()


def create_table():
    with db_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed BOOLEAN DEFAULT 0,
                priority TEXT DEFAULT 'Medium',
                due_date TEXT
            )
        """)

        # Upgrade existing database safely
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
        }

        if "priority" not in columns:
            conn.execute(
                "ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'"
            )

        if "due_date" not in columns:
            conn.execute(
                "ALTER TABLE tasks ADD COLUMN due_date TEXT"
            )


def add_task(title, priority="Medium", due_date=None):
    title = title.strip()

    if not title:
        return "Error: Task title cannot be empty."

    if priority not in VALID_PRIORITIES:
        return "Error: Priority must be Low, Medium, or High."

    if due_date is not None:
        try:
            date.fromisoformat(due_date)
        except (ValueError, TypeError):
            return "Error: Due date must be YYYY-MM-DD."

    with db_connection() as conn:
        conn.execute(
            """
            INSERT INTO tasks (title, priority, due_date)
            VALUES (?, ?, ?)
            """,
            (title, priority, due_date)
        )

    return f"Task added: {title}"


def list_tasks():
    with db_connection() as conn:
        cursor = conn.execute(
            """
            SELECT id, title, completed, priority, due_date
            FROM tasks
            """
        )
        tasks = cursor.fetchall()

    return tasks


def complete_task(task_id):
    with db_connection() as conn:
        cursor = conn.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            return f"Error: Task {task_id} not found."

    return f"Task {task_id} marked as completed."


def delete_task(task_id):
    with db_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            return f"Error: Task {task_id} not found."

    return f"Task {task_id} deleted."