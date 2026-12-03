"""Interactive Groq client for the MCP personal task assistant."""

import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODEL = "openai/gpt-oss-20b"
SERVER_PATH = Path(__file__).with_name("server.py")
RESOURCE_URI = "tasks://all"


def _tool_schemas(mcp_tools):
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema,
            },
        }
        for tool in mcp_tools
    ]


def _text_from_result(result):
    return "\n".join(
        item.text for item in result.content if hasattr(item, "text")
    ) or "The MCP server returned no text."


async def _groq_completion(client, **kwargs):
    return await asyncio.to_thread(client.chat.completions.create, **kwargs)


async def _run_assistant(session, client, schemas, history, user_text):
    history.append({"role": "user", "content": user_text})

    while True:
        try:
            response = await _groq_completion(
                client,
                model=MODEL,
                messages=history,
                tools=schemas,
                tool_choice="auto",
            )
        except Exception as exc:
            print(f"Groq request failed: {exc}\n")
            return

        message = response.choices[0].message
        history.append(message.model_dump(exclude_none=True))
        if not message.tool_calls:
            print(f"\nAssistant: {message.content or ''}\n")
            return

        for call in message.tool_calls:
            name = call.function.name
            try:
                arguments = json.loads(call.function.arguments or "{}")
                if not isinstance(arguments, dict):
                    raise ValueError("Tool arguments must be a JSON object.")
            except (json.JSONDecodeError, ValueError) as exc:
                result_text = f"Invalid arguments for {name}: {exc}"
            else:
                if name == "remove_task":
                    task_id = arguments.get("task_id")
                    answer = input(
                        f"Delete task ID {task_id}? Type 'yes' to confirm: "
                    ).strip().lower()
                    if answer != "yes":
                        result_text = "Deletion cancelled by user; task was not deleted."
                        history.append({
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": result_text,
                        })
                        print("Deletion cancelled.\n")
                        continue

                try:
                    result = await session.call_tool(name, arguments=arguments)
                    result_text = _text_from_result(result)
                    if result.isError:
                        result_text = f"Tool error: {result_text}"
                except Exception as exc:
                    result_text = f"MCP tool call failed: {exc}"

            history.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result_text,
            })


async def _show_daily_plan(session, client):
    try:
        result = await session.get_prompt("plan_my_day", arguments={})
        messages = []
        for message in result.messages:
            content = message.content
            text = content.text if hasattr(content, "text") else str(content)
            role = getattr(message.role, "value", message.role)
            messages.append({"role": str(role), "content": text})
        if not messages:
            print("The plan_my_day prompt returned no messages.\n")
            return
        response = await _groq_completion(client, model=MODEL, messages=messages)
        print(f"\n{response.choices[0].message.content or ''}\n")
    except Exception as exc:
        print(f"Daily plan request failed: {exc}\n")


async def main():
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("GROQ_API_KEY is not set. Add it to .env or your environment.")
        return

    try:
        groq_client = Groq()
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_PATH)],
            cwd=str(SERVER_PATH.parent),
            env=os.environ.copy(),
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                discovered = await session.list_tools()
                schemas = _tool_schemas(discovered.tools)
                names = [tool.name for tool in discovered.tools]
                print("MCP tools: " + (", ".join(names) or "none"))
                history = [{
                    "role": "system",
                    "content": (
                        "You are a personal task assistant. Use discovered MCP tools "
                        "for task operations. Never claim an operation succeeded unless "
                        "the tool confirms it. Ask for missing or ambiguous details. "
                        "Use ISO dates (YYYY-MM-DD)."
                    ),
                }]
                print("Commands: /plan for a daily plan, /tasks to read tasks://all, "
                      "exit to quit.\n")

                while True:
                    try:
                        user_text = input("You: ").strip()
                    except (EOFError, KeyboardInterrupt):
                        print("\nGoodbye!")
                        break
                    if user_text.lower() in {"exit", "quit"}:
                        print("Goodbye!")
                        break
                    if not user_text:
                        continue
                    if user_text.lower() == "/plan":
                        await _show_daily_plan(session, groq_client)
                    elif user_text.lower() == "/tasks":
                        try:
                            resource = await session.read_resource(RESOURCE_URI)
                            print("\n" + "\n".join(
                                item.text for item in resource.contents
                                if hasattr(item, "text")
                            ) + "\n")
                        except Exception as exc:
                            print(f"Could not read {RESOURCE_URI}: {exc}\n")
                    else:
                        await _run_assistant(
                            session, groq_client, schemas, history, user_text
                        )
    except Exception as exc:
        print(f"Could not start the task assistant: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
