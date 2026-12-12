from mcp.server import MCPServer

import product_tools


mcp = MCPServer("HBntory Product Server")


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
    """Get product details by its numeric product ID."""

    return product_tools.get_product_details(product_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
