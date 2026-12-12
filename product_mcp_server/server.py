
from mcp.server import MCPServer

import product_tools
import stock_tools


mcp = MCPServer("HBntory MCP Server")


@mcp.tool()
def list_products(
    query: str = "",
    limit: int = 20,
    offset: int = 0
) -> dict:
    """List or search products in the external catalog."""

    return product_tools.list_products(
        query, limit, offset
    )


@mcp.tool()
def get_product_details(product_id: int) -> dict:
    """Get product details by numeric product ID."""

    return product_tools.get_product_details(product_id)


@mcp.tool()
def get_product_stock(product_id: int) -> dict:
    """Find available quantities across all branches."""

    return stock_tools.get_product_stock(product_id)


@mcp.tool()
def get_branch_stock(branch_name: str) -> dict:
    """List available product IDs and quantities in a branch."""

    return stock_tools.get_branch_stock(branch_name)


@mcp.tool()
def check_shopping_list(
    items: list[dict[str, int]]
) -> dict:
    """Check a shopping list containing product_id and quantity."""

    return stock_tools.check_shopping_list(items)


if __name__ == "__main__":
    mcp.run(transport="stdio")
