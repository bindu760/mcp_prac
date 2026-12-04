
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover prompts
            prompts = await session.list_prompts()

            print("\nAvailable MCP Prompts:\n")

            for prompt in prompts.prompts:
                print(f"- {prompt.name}")
                print(f"  Description: {prompt.description}")

            # Check whether prompt exists
            prompt_names = [
                prompt.name for prompt in prompts.prompts
            ]

            if "plan_my_day" not in prompt_names:
                print("\nERROR: plan_my_day prompt not found.")
                return

            # Retrieve prompt
            print("\nRetrieving plan_my_day...\n")

            result = await session.get_prompt(
                "plan_my_day",
                arguments={}
            )

            for message in result.messages:

                content = message.content

                if hasattr(content, "text"):
                    print(content.text)
                else:
                    print(content)


if __name__ == "__main__":
    asyncio.run(main())
