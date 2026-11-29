
from mcp.server.fastmcp import FastMCP

from database import (
    create_table,
    add_task,
    list_tasks,
    complete_task,
    delete_task,
)

mcp = FastMCP("Personal Task Manager")

# Initialize database
create_table()


@mcp.tool()
def create_new_task(title: str) -> str:
    """Create a new task using its title."""

    try:
        if not title or not title.strip():
            return "Error: Task title cannot be empty."

        result = add_task(title)
        return result

    except Exception as e:
        return f"Error creating task: {str(e)}"


@mcp.tool()
def get_all_tasks() -> str:
    """Retrieve all saved tasks."""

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

    except Exception as e:
        return f"Error retrieving tasks: {str(e)}"


@mcp.tool()
def mark_task_completed(task_id: int) -> str:
    """Mark a task as completed using its ID."""

    try:
        if task_id <= 0:
            return "Error: Task ID must be a positive integer."

        result = complete_task(task_id)
        return result

    except Exception as e:
        return f"Error completing task: {str(e)}"


@mcp.tool()
def remove_task(task_id: int) -> str:
    """Delete a task using its ID."""

    try:
        if task_id <= 0:
            return "Error: Task ID must be a positive integer."

        result = delete_task(task_id)
        return result

    except Exception as e:
        return f"Error deleting task: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
