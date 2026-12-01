
import asyncio
import json
import sys

from dotenv import load_dotenv
from groq import Groq

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


load_dotenv()

groq_client = Groq()

MODEL = "openai/gpt-oss-20b"


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize MCP session
            await session.initialize()

            # Discover MCP tools
            mcp_tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in mcp_tools.tools:
                print(f"- {tool.name}")

            # Convert MCP tools into Groq function schemas
            tools = []

            for tool in mcp_tools.tools:

                tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    }
                })

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a Personal Task Assistant connected to an MCP server. "
                        "Use the available tools to manage tasks. "
                        "Do not claim a task was created, completed, or deleted "
                        "unless the tool confirms it. "
                        "For task dates, use YYYY-MM-DD. "
                        "Use tools whenever appropriate."
                    )
                }
            ]

            print("\nMCP Personal Task Assistant is ready!")
            print("Type 'exit' or 'quit' to stop.\n")

            # User conversation loop
            while True:

                user_input = input("You: ").strip()

                if user_input.lower() in ("exit", "quit"):
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                messages.append({
                    "role": "user",
                    "content": user_input,
                })

                # LLM loop
                while True:

                    response = groq_client.chat.completions.create(
                        model=MODEL,
                        messages=messages,
                        tools=tools,
                        tool_choice="auto",
                    )

                    response_message = response.choices[0].message

                    messages.append(
                        response_message.model_dump(exclude_none=True)
                    )

                    # No tool calls -> display normal response
                    if not response_message.tool_calls:

                        print(
                            "\nAssistant:",
                            response_message.content or "",
                            "\n"
                        )

                        break

                    # Process tool calls
                    for tool_call in response_message.tool_calls:

                        tool_name = tool_call.function.name

                        tool_args = json.loads(
                            tool_call.function.arguments
                        )

                        # Confirmation before deleting
                        if tool_name == "remove_task":

                            task_id = tool_args.get("task_id")

                            print("\n[Confirmation Required]")
                            print(
                                f"AI wants to delete task ID: {task_id}"
                            )

                            confirmation = input(
                                "Confirm deletion? (yes/no): "
                            ).strip().lower()

                            if confirmation != "yes":

                                tool_result = (
                                    "Deletion cancelled by user. "
                                    "The task was not deleted."
                                )

                                print("Deletion cancelled.\n")

                                messages.append({
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "content": tool_result,
                                })

                                continue

                        print(
                            f"\n[Calling MCP Tool: {tool_name}]"
                        )

                        # Execute MCP tool
                        result = await session.call_tool(
                            tool_name,
                            arguments=tool_args,
                        )

                        # Extract result text
                        tool_result = "\n".join(
                            content.text
                            for content in result.content
                            if hasattr(content, "text")
                        )

                        if result.isError:
                            tool_result = (
                                "Tool returned an error: "
                                + tool_result
                            )

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": tool_result,
                        })


if __name__ == "__main__":
    asyncio.run(main())
