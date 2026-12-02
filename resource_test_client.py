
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

            # Initialize MCP connection
            await session.initialize()

            # Discover resources
            resources = await session.list_resources()

            print("\nAvailable MCP Resources:\n")

            for resource in resources.resources:

                print(f"- {resource.name}")
                print(f"  URI: {resource.uri}")

            # Read resource
            resource_uri = "tasks://all"

            print(f"\nReading {resource_uri}...\n")

            result = await session.read_resource(resource_uri)

            for content in result.contents:

                if hasattr(content, "text"):
                    print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
