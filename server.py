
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


# FORMAT TASKS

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


# -----------------------------
# MCP TOOL 1: CREATE TASK
# -----------------------------

@mcp.tool()
def create_new_task(
    title: str,
    priority: str = "Medium",
    due_date: str = None
):
    """Create a task with optional priority and due date."""

    return add_task(title, priority, due_date)


# -----------------------------
# MCP TOOL 2: GET ALL TASKS
# -----------------------------

@mcp.tool()
def get_all_tasks():
    """Retrieve all tasks from the database."""

    return format_tasks(list_tasks())


# -----------------------------
# MCP TOOL 3: COMPLETE TASK
# -----------------------------

@mcp.tool()
def mark_task_completed(task_id: int):
    """Mark a task as completed using its ID."""

    return complete_task(task_id)


# -----------------------------
# MCP TOOL 4: DELETE TASK
# -----------------------------

@mcp.tool()
def remove_task(task_id: int):
    """Delete a task using its ID."""

    return delete_task(task_id)


# -----------------------------
# MCP TOOL 5: FILTER PRIORITY
# -----------------------------

@mcp.tool()
def get_tasks_by_priority(priority: str):
    """Get tasks filtered by Low, Medium or High priority."""

    tasks = filter_tasks(priority=priority)

    return format_tasks(tasks)


# -----------------------------
# MCP TOOL 6: FILTER STATUS
# -----------------------------

@mcp.tool()
def get_tasks_by_status(status: str):
    """Get tasks filtered by Pending or Completed status."""

    tasks = filter_tasks(status=status)

    return format_tasks(tasks)


# -----------------------------
# MCP TOOL 7: OVERDUE TASKS
# -----------------------------

@mcp.tool()
def get_overdue_task_list():
    """Get all pending tasks whose due dates have passed."""

    return format_tasks(get_overdue_tasks())


# -----------------------------
# MCP TOOL 8: TASK SUMMARY
# -----------------------------

@mcp.tool()
def get_task_summary_report():
    """Get task statistics including completed, pending and overdue."""

    summary = get_task_summary()

    return (
        "Task Summary:\n"
        f"Total tasks: {summary['total']}\n"
        f"Completed: {summary['completed']}\n"
        f"Pending: {summary['pending']}\n"
        f"High priority pending: {summary['high_priority']}\n"
        f"Overdue: {summary['overdue']}"
    )


# -----------------------------
# MCP RESOURCE: ALL TASKS
# -----------------------------

@mcp.resource("tasks://all")
def task_database_resource():
    """Read all tasks from the task database."""

    tasks = list_tasks()

    return format_tasks(tasks)


# -----------------------------
# MCP PROMPT: DAILY PLANNER
# -----------------------------

@mcp.prompt()
def plan_my_day():
    """Generate a daily plan using the user's current tasks."""

    tasks = list_tasks()
    task_data = format_tasks(tasks)

    return f"""
You are a productivity planning assistant.

Here are the user's current tasks:

{task_data}

Create a realistic daily schedule.

Instructions:
1. Prioritize High priority tasks first.
2. Consider overdue tasks urgent.
3. Include only pending tasks in the new schedule.
4. Do not include completed tasks as new work.
5. Include reasonable breaks.
6. Do not invent tasks.
7. If there are no pending tasks, tell the user.

Create a clear and practical daily plan.
"""


# -----------------------------
# START MCP SERVER
# -----------------------------

if __name__ == "__main__":
    mcp.run()
