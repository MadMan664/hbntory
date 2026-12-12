import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main():

    server_path = Path(__file__).with_name("server.py")

    server = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    async with Client(server) as client:

        tools = await client.list_tools()

        print("\nAvailable tools:")

        for tool in tools.tools:
            print("-", tool.name)

        print("\nTest 1: List products")

        result = await client.call_tool(
            "list_products",
            {"limit": 3}
        )

        print(result.content)

        print("\nTest 2: Product details")

        result = await client.call_tool(
            "get_product_details",
            {"product_id": 1}
        )

        print(result.content)

        print("\nTest 3: Unknown product")

        result = await client.call_tool(
            "get_product_details",
            {"product_id": 999999}
        )

        print(result.content)


if __name__ == "__main__":
    asyncio.run(main())

