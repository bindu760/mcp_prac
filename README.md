# MCP Personal Task Assistant

A command-line task assistant that uses Groq for natural-language requests, the Model Context Protocol (MCP) to connect an AI client to task operations, and SQLite for local persistence.

## Features

- Create tasks with a Low, Medium, or High priority and an optional `YYYY-MM-DD` due date.
- List, complete, delete, and filter tasks by priority or status.
- View overdue tasks and a summary of task counts.
- Let Groq select from tools discovered dynamically from the MCP server.
- Confirm deletions in the client before calling the delete tool.
- Read the `tasks://all` resource and request a daily plan using the `plan_my_day` prompt.
- Use a local SQLite database. Set `TASKS_DB_PATH` to use a different file.

## Architecture

```mermaid
flowchart LR
    U[User] --> C[client.py: Groq + MCP client]
    C <-->|stdio| S[server.py: FastMCP]
    S --> T[Eight task tools]
    S --> R[tasks://all resource]
    S --> P[plan_my_day prompt]
    T --> D[(SQLite: tasks.db)]
    R --> D
    P --> D
```

### MCP interfaces

| Kind | Name | Purpose |
|---|---|---|
| Tool | `create_new_task` | Add a task with optional priority and due date |
| Tool | `get_all_tasks` | List all tasks |
| Tool | `mark_task_completed` | Mark a task complete by ID |
| Tool | `remove_task` | Delete a task by ID (the interactive client asks first) |
| Tool | `get_tasks_by_priority` | Filter by Low, Medium, or High |
| Tool | `get_tasks_by_status` | Filter by Pending or Completed |
| Tool | `get_overdue_task_list` | List overdue pending tasks |
| Tool | `get_task_summary_report` | Report task totals and overdue/high-priority counts |
| Resource | `tasks://all` | Read a text view of all SQLite tasks |
| Prompt | `plan_my_day` | Build planning instructions from current tasks; completed tasks are excluded from pending work |

## Project structure

```text
mcp_prac/
├── client.py                 # Interactive Groq and MCP client
├── server.py                 # MCP tools, resource, and prompt
├── database.py               # SQLite operations and input validation
├── mcp_test_client.py        # Direct MCP client example
├── prompt_test_client.py     # MCP prompt inspection example
├── prompt_ai_client.py       # Groq daily-plan example
├── resource_test_client.py   # MCP resource reading example
├── requirements.txt
├── .env.example
└── test/
    ├── test_database.py
    └── test_mcp_server.py
```

The default database is `tasks.db` beside the Python files. It is created on first run and is ignored by Git. Existing databases are migrated to add the priority and due-date columns when needed.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/bindu760/mcp_prac.git
cd mcp_prac
python -m venv .venv
```

Activate the environment (`.venv\Scripts\Activate.ps1` in PowerShell, or `source .venv/bin/activate` on macOS/Linux), then install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and put your Groq key in the local `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
# Optional: use another SQLite file
# TASKS_DB_PATH=C:/path/to/tasks.db
```

The `.env` file and database are excluded from Git. Never put a real API key in source code or commit it.

## Run

Start the all-in-one assistant:

```bash
python client.py
```

Enter task requests in natural language, for example:

- `Add a high priority task to prepare the project demo by 2026-12-10`
- `Show my pending tasks`
- `Mark task 3 complete`
- `What high priority tasks are overdue?`
- `Give me a summary of my tasks`
- `/plan` to retrieve `plan_my_day` and ask Groq to turn it into a schedule
- `/tasks` to read the `tasks://all` resource directly

Type `exit` or `quit` to stop. The client asks for explicit confirmation before deleting a task.

For direct MCP demonstrations, run `python mcp_test_client.py`, `python prompt_test_client.py`, or `python resource_test_client.py`. `prompt_ai_client.py` retrieves the planning prompt and sends it to Groq.

## Tests

Run the database unit tests and the stdio MCP integration test (which uses a temporary database):

```bash
python -m pytest -q
```

The automated tests do not need a Groq API key. Live Groq responses require a valid `GROQ_API_KEY`.

## Technologies

Python, SQLite, FastMCP / MCP, Groq API, `python-dotenv`, and pytest.
