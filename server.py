
import logging

from mcp.server.fastmcp import FastMCP

from database import (
    create_table,
    add_task,
    list_tasks,
    complete_task,
    delete_task,
    filter_tasks,
    get_overdue_tasks,
    get_task_summary,
)

logging.basicConfig(level=logging.ERROR)

logger = logging.getLogger(__name__)

mcp = FastMCP("Personal Task Manager")

# Initialize database
create_table()


def format_tasks(tasks):

    if not tasks:
        return "No tasks found."

    output = []

    for task in tasks:

        task_id, title, completed, priority, due_date = task

        status = "Completed" if completed else "Pending"

        due = due_date if due_date else "No deadline"

        output.append(
            f"ID: {task_id} | "
            f"Title: {title} | "
            f"Status: {status} | "
            f"Priority: {priority} | "
            f"Due: {due}"
        )

    return "\n".join(output)


# TOOL 1: CREATE TASK

@mcp.tool()
def create_new_task(
    title: str,
    priority: str = "Medium",
    due_date: str = None
):
    """Create a task with optional priority and due date."""

    result = add_task(title, priority, due_date)

    logger.info("Create task request")

    return result


# TOOL 2: GET ALL TASKS

@mcp.tool()
def get_all_tasks():
    """Retrieve all tasks from the database."""

    tasks = list_tasks()

    return format_tasks(tasks)


# TOOL 3: COMPLETE TASK

@mcp.tool()
def mark_task_completed(task_id: int):
    """Mark a task as completed using its task ID."""

    result = complete_task(task_id)

    logger.info("Complete task request")

    return result


# TOOL 4: DELETE TASK

@mcp.tool()
def remove_task(task_id: int):
    """Delete a task using its task ID."""

    result = delete_task(task_id)

    logger.info("Delete task request")

    return result


# TOOL 5: FILTER BY PRIORITY

@mcp.tool()
def get_tasks_by_priority(priority: str):
    """Retrieve tasks filtered by Low, Medium or High priority."""

    tasks = filter_tasks(priority=priority)

    return format_tasks(tasks)


# TOOL 6: FILTER BY STATUS

@mcp.tool()
def get_tasks_by_status(status: str):
    """Retrieve tasks filtered by Pending or Completed status."""

    tasks = filter_tasks(status=status)

    return format_tasks(tasks)


# TOOL 7: GET OVERDUE TASKS

@mcp.tool()
def get_overdue_task_list():
    """Retrieve all pending tasks whose due dates have passed."""

    tasks = get_overdue_tasks()

    return format_tasks(tasks)


# TOOL 8: TASK SUMMARY

@mcp.tool()
def get_task_summary_report():
    """Get statistics about total, completed, pending, high priority and overdue tasks."""

    summary = get_task_summary()

    return (
        "Task Summary:\n"
        f"Total tasks: {summary['total']}\n"
        f"Completed: {summary['completed']}\n"
        f"Pending: {summary['pending']}\n"
        f"High priority pending: {summary['high_priority']}\n"
        f"Overdue: {summary['overdue']}"
    )


if __name__ == "__main__":
    mcp.run()
