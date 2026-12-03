"""End-to-end checks for MCP tools, resource, and prompt over stdio."""

import asyncio
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _text(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


def test_mcp_tools_resource_and_prompt(tmp_path):
    async def exercise_server():
        environment = os.environ.copy()
        environment["TASKS_DB_PATH"] = str(tmp_path / "mcp_test_tasks.db")
        params = StdioServerParameters(
            command=sys.executable,
            args=[str(PROJECT_ROOT / "server.py")],
            cwd=str(PROJECT_ROOT),
            env=environment,
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                expected = {
                    "create_new_task", "get_all_tasks", "mark_task_completed",
                    "remove_task", "get_tasks_by_priority", "get_tasks_by_status",
                    "get_overdue_task_list", "get_task_summary_report",
                }
                assert {tool.name for tool in tools.tools} == expected

                yesterday = (date.today() - timedelta(days=1)).isoformat()
                created = await session.call_tool(
                    "create_new_task",
                    {"title": "Integration task", "priority": "High", "due_date": yesterday},
                )
                assert "Task added: Integration task" in _text(created)
                await session.call_tool(
                    "create_new_task", {"title": "Second task", "priority": "Low"}
                )

                assert "Integration task" in _text(
                    await session.call_tool("get_all_tasks", {})
                )
                assert "Integration task" in _text(
                    await session.call_tool("get_tasks_by_priority", {"priority": "High"})
                )
                assert "Second task" in _text(
                    await session.call_tool("get_tasks_by_status", {"status": "Pending"})
                )
                assert "Integration task" in _text(
                    await session.call_tool("get_overdue_task_list", {})
                )
                assert "Overdue: 1" in _text(
                    await session.call_tool("get_task_summary_report", {})
                )

                assert "marked as completed" in _text(
                    await session.call_tool("mark_task_completed", {"task_id": 1})
                )
                daily_prompt = await session.get_prompt("plan_my_day", arguments={})
                prompt_text = " ".join(
                    item.content.text for item in daily_prompt.messages
                    if hasattr(item.content, "text")
                )
                assert "Second task" in prompt_text
                assert "Integration task" in prompt_text
                assert "Completed" in prompt_text

                resources = await session.list_resources()
                assert any(str(item.uri) == "tasks://all" for item in resources.resources)
                resource = await session.read_resource("tasks://all")
                assert "Integration task" in " ".join(
                    item.text for item in resource.contents if hasattr(item, "text")
                )
                deleted = await session.call_tool("remove_task", {"task_id": 2})
                assert "Task 2 deleted" in _text(deleted)

    asyncio.run(exercise_server())
