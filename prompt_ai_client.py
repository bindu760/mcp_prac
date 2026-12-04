
import asyncio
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

            # Initialize MCP
            await session.initialize()

            print("\nConnected to MCP Server!")

            # Discover prompts
            prompts = await session.list_prompts()

            print("\nAvailable MCP Prompts:\n")

            for prompt in prompts.prompts:
                print(f"- {prompt.name}")

            # Verify prompt exists
            prompt_names = [
                prompt.name for prompt in prompts.prompts
            ]

            if "plan_my_day" not in prompt_names:
                print("\nERROR: plan_my_day prompt not found.")
                return

            # Retrieve prompt
            print("\nRetrieving plan_my_day prompt...")

            result = await session.get_prompt(
                "plan_my_day",
                arguments={}
            )

            # Convert MCP prompt messages
            messages = []

            for message in result.messages:

                content = message.content

                if hasattr(content, "text"):
                    text_content = content.text
                else:
                    text_content = str(content)

                role = message.role

                if hasattr(role, "value"):
                    role = role.value
                else:
                    role = str(role)

                messages.append({
                    "role": role,
                    "content": text_content
                })

            if not messages:
                print("No prompt messages received.")
                return

            # Generate AI response
            print("\nGenerating your daily plan with Groq AI...\n")

            response = await asyncio.to_thread(
                groq_client.chat.completions.create,
                model=MODEL,
                messages=messages
            )

            answer = response.choices[0].message.content

            print("\n" + "=" * 50)
            print("YOUR AI DAILY PLAN")
            print("=" * 50)

            print(answer)

            print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
