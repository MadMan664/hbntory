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

## AI Access to Stock

- Selected: read-only stock tools in our own Product MCP Server, instead of a third-party database MCP tool such as MCP Toolbox for Databases.
- Main benefit: the agent can only call a few fixed queries (stock of a product across branches, stock of one branch, a shopping-list check). It cannot write, cannot read the users table and cannot run arbitrary SQL.
- Main trade-off: we write and maintain these tools ourselves, and the agent can only answer the questions they cover.
