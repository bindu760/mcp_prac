
import sqlite3
import os
from contextlib import contextmanager
from datetime import date
from pathlib import Path

DB_NAME = os.environ.get(
    "TASKS_DB_PATH",
    str(Path(__file__).with_name("tasks.db")),
)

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

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(tasks)"
            ).fetchall()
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

    if not isinstance(title, str) or not title.strip():
        return "Error: Task title cannot be empty."

    title = title.strip()

    if priority not in VALID_PRIORITIES:
        return "Error: Priority must be Low, Medium, or High."

    if due_date is not None:
        if not isinstance(due_date, str):
            return "Error: Due date must be YYYY-MM-DD."

        try:
            parsed_date = date.fromisoformat(due_date)

            if parsed_date.isoformat() != due_date:
                return "Error: Due date must be YYYY-MM-DD."

        except ValueError:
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
        cursor = conn.execute("""
            SELECT id, title, completed, priority, due_date
            FROM tasks
            ORDER BY id
        """)

        return cursor.fetchall()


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


def filter_tasks(priority=None, status=None):

    query = """
        SELECT id, title, completed, priority, due_date
        FROM tasks
        WHERE 1=1
    """

    params = []

    if priority:

        if priority not in VALID_PRIORITIES:
            return []

        query += " AND priority = ?"
        params.append(priority)

    if status:

        if status.lower() == "pending":
            query += " AND completed = 0"

        elif status.lower() == "completed":
            query += " AND completed = 1"

        else:
            return []

    query += " ORDER BY id"

    with db_connection() as conn:
        cursor = conn.execute(query, params)

        return cursor.fetchall()


def get_overdue_tasks():

    today = date.today().isoformat()

    with db_connection() as conn:
        cursor = conn.execute("""
            SELECT id, title, completed, priority, due_date
            FROM tasks
            WHERE completed = 0
            AND due_date IS NOT NULL
            AND due_date < ?
            ORDER BY due_date
        """, (today,))

        return cursor.fetchall()


def get_task_summary():

    with db_connection() as conn:

        cursor = conn.execute("""
            SELECT
                COUNT(*) AS total,

                SUM(
                    CASE WHEN completed = 1
                    THEN 1 ELSE 0 END
                ) AS completed,

                SUM(
                    CASE WHEN completed = 0
                    THEN 1 ELSE 0 END
                ) AS pending,

                SUM(
                    CASE WHEN priority = 'High'
                    AND completed = 0
                    THEN 1 ELSE 0 END
                ) AS high_priority

            FROM tasks
        """)

        result = cursor.fetchone()

    total, completed, pending, high_priority = result

    overdue = len(get_overdue_tasks())

    return {
        "total": total or 0,
        "completed": completed or 0,
        "pending": pending or 0,
        "high_priority": high_priority or 0,
        "overdue": overdue
    }
