# Product MCP Server Tests

## Test Command

python product_mcp_server/test_mcp.py

## Test Results

| Test | Expected Result | Status |
|---|---|---|
| Tool discovery | Two available tools | Passed |
| List products | Valid product list | Passed |
| Product details | Correct product information | Passed |
| Unknown product | Product not found | Passed |
| API unavailable | Clear error without crashing | Passed |

## Transport

MCP over stdio.

## External Product API

http://localhost:5001

## Error Handling

- Unknown product
- Connection failure
- Request timeout
- Invalid JSON response

## Conclusion

The MCP server successfully retrieves product information
and handles external API unavailability without crashing.


## Stock MCP Tools

### Test Command

python product_mcp_server/test_stock.py

### Test Results

| Test | Expected Result | Status |
|---|---|---|
| Product stock | Correct quantities across branches | Passed |
| Branch stock | Available products in the branch | Passed |
| Single branch | Suitable branch identified | Passed |
| Multiple branches | Valid allocation plan | Passed |
| Insufficient stock | Shortages identified | Passed |
| Invalid quantity | Validation error | Passed |
| Unknown branch | Branch not found | Passed |
| Empty shopping list | Validation error | Passed |
| Database failure (simulated) | Clear error message | Passed |

### Database Security

- SQLite connection uses read-only mode.
- Tools query branches and stock tables only.
- Employee information is not exposed.
- Stock modification is not supported.

### Limitations

- SQLite is the supported database.
- Shopping list allocation does not guarantee the minimum number of branches.
- Stock availability is checked without reserving products.
