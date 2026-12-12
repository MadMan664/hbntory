
# HBntory Integration Tests

## Services

- Backoffice: port 5000
- External Product API: port 5001
- AI Query Service: port 5002
- Client Web Interface: port 5500

## Testing Method

Automated browser integration testing using Playwright.

## Test Results

| Test | Result | Status |
|---|---|---|
| Initial stock query | 10 units | Passed |
| Stock addition | 15 units | Passed |
| Stock removal | 10 units | Passed |
| Product API outage | Unavailable response | Passed |
| Product API recovery | Service restarted | Passed |

## Conclusion

The Backoffice, database, MCP server, AI agent,
AI Query Service and customer interface are successfully
integrated for the tested scenarios.

Stock updates are reflected in AI responses without
restarting the AI service.

The assistant handles external API unavailability
without fabricating product information.

## Known UI Issue

The client interface displays Markdown formatting
as plain text. Markdown rendering should be improved.
