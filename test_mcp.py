
import asyncio
import sys

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            str(Path(__file__).with_name("mcp_server.py"))
        ]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Verfügbare Tools entdecken
            tools = await session.list_tools()

            print("Verfügbare MCP-Tools:")

            for tool in tools.tools:
                print(tool.name)
                print(tool.inputSchema)

            # Ein Tool aufrufen
            result = await session.call_tool(
                "lookup_fee",
                arguments={
                    "service": "wohnsitzummeldung"
                }
            )

            print("\nErgebnis:")
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
