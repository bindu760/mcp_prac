import logging

from mcp.server.fastmcp import FastMCP

from database import (
    create_table,
    add_task,
    list_tasks,
    complete_task,
    delete_task,
)

# Logging errors to stderr
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

mcp = FastMCP("Personal Task Manager")

# Initialize database
create_table()


@mcp.tool()
def create_new_task(title: str) -> str:
    """Create a new task using its title."""

    if not isinstance(title, str) or not title.strip():
        return "Error: Task title cannot be empty."

    try:
        return add_task(title)

    except Exception:
        logger.exception("Failed to create task")
        return "Error: Unable to create task."


@mcp.tool()
def get_all_tasks() -> str:
    """Retrieve all saved tasks with their status."""

    try:
        tasks = list_tasks()

        if not tasks:
            return "No tasks found."

        result = []

        for task in tasks:
            task_id, title, completed = task

            status = "Completed" if completed else "Pending"

            result.append(
                f"ID: {task_id} | Task: {title} | Status: {status}"
            )

        return "\n".join(result)

    except Exception:
        logger.exception("Failed to retrieve tasks")
        return "Error: Unable to retrieve tasks."


@mcp.tool()
def mark_task_completed(task_id: int) -> str:
    """Mark a task as completed using its ID."""

    if not isinstance(task_id, int) or isinstance(task_id, bool):
        return "Error: Task ID must be an integer."

    if task_id <= 0:
        return "Error: Task ID must be a positive integer."

    try:
        return complete_task(task_id)

    except Exception:
        logger.exception("Failed to complete task")
        return "Error: Unable to complete task."


@mcp.tool()
def remove_task(task_id: int) -> str:
    """Delete a task using its ID."""

    if not isinstance(task_id, int) or isinstance(task_id, bool):
        return "Error: Task ID must be an integer."

    if task_id <= 0:
        return "Error: Task ID must be a positive integer."

    try:
        return delete_task(task_id)

    except Exception:
        logger.exception("Failed to delete task")
        return "Error: Unable to delete task."


if __name__ == "__main__":
    mcp.run(transport="stdio")