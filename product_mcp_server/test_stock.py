import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def test(client, title, tool, arguments):

    result = await client.call_tool(tool, arguments)

    data = json.loads(result.content[0].text)

    print("\n" + title)
    print(json.dumps(data, indent=2))

    return data


async def main():

    server = StdioServerParameters(
        command=sys.executable,
        args=[
            str(Path(__file__).with_name("server.py"))
        ]
    )

    async with Client(server) as client:

        tools = await client.list_tools()

        print("Available tools:")

        for tool in tools.tools:
            print("-", tool.name)

        result = await test(
            client,
            "Test 1: Product stock",
            "get_product_stock",
            {"product_id": 1}
        )

        assert result["total_quantity"] == 15

        result = await test(
            client,
            "Test 2: Branch stock",
            "get_branch_stock",
            {"branch_name": "Riyadh"}
        )

        assert result["branch"] == "Riyadh"

        result = await test(
            client,
            "Test 3: Single branch",
            "check_shopping_list",
            {"items": [
                {"product_id": 1, "quantity": 3},
                {"product_id": 6, "quantity": 4}
            ]}
        )

        assert result["status"] == "single_branch_available"
        assert "Jeddah" in result["branches"]

        result = await test(
            client,
            "Test 4: Multiple branches",
            "check_shopping_list",
            {"items": [
                {"product_id": 1, "quantity": 12}
            ]}
        )

        assert result["status"] == "multiple_branches_required"

        result = await test(
            client,
            "Test 5: Insufficient stock",
            "check_shopping_list",
            {"items": [
                {"product_id": 1, "quantity": 100}
            ]}
        )

        assert result["status"] == "insufficient_stock"

        result = await test(
            client,
            "Test 6: Invalid quantity",
            "check_shopping_list",
            {"items": [
                {"product_id": 1, "quantity": -5}
            ]}
        )

        assert "error" in result

        print("\nAll stock tests passed!")


if __name__ == "__main__":
    asyncio.run(main())

