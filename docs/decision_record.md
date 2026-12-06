# Decision Record

## Backoffice

- Selected: Server-Side Rendering.
- Main benefit: one application builds the pages and checks permissions, with very little JavaScript.
- Main trade-off: every action reloads the page, and the interface is tied to the backend.

## Client Web Interface to AI Query Service

- Selected: REST.
- Main benefit: each question is independent, so one request and one response is enough; simple to build and test.
- Main trade-off: no streaming; the answer appears only when it is complete.

## AI Query Service to MCP Tools

- Selected: stdio (the AI Query Service starts the Product MCP Server).
- Main benefit: nothing extra to run and no extra port.
- Main trade-off: the MCP server must run on the same machine as the AI Query Service and cannot be shared with other clients.
