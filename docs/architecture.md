# Architecture

## Services and Responsibilities

- Backoffice: authenticated web application for internal users. Common users manage the stock of their own branch; the admin manages users.
- Relational Database: stores users, branches and stock quantities.
- Product API: external, read-only source of product data, provided as a Docker container.
- Product MCP Server: gives the AI agent tools to list products and get product details from the Product API, and read-only access to stock.
- AI Query Service: independent backend that answers natural-language questions from the Client Web Interface using an AI agent.
- Client Web Interface: public page where anonymous users ask questions about products and stock.

## Service Communication

- Employees and admin to Backoffice: HTTP, server-rendered pages, after login.
- Backoffice to Database: SQLAlchemy, read and write.
- Backoffice to Product API: HTTP requests, JSON responses.
- Customers to Client Web Interface: HTTP.
- Client Web Interface to AI Query Service: REST.
- AI Query Service to Product MCP Server: MCP over stdio.
- Product MCP Server to Product API: HTTP requests, JSON responses.
- Product MCP Server to Database: read-only queries on branches and stock.

## Data Stored Locally

- Users: username, password hash, role, branch, deleted status.
- Branches.
- Stock: branch, product identifier, quantity.

## Data from the Product API

- Product names, descriptions, prices, images and all other product metadata.
- Stock is linked to a product only by its Product API identifier.

## AI Access to Product and Stock Information

- The agent only uses the tools of the Product MCP Server.
- Product tools call the Product API to list products and get product details.
- Read-only stock tools read the branches and stock tables. They never write and never read users.

## Service Diagram

- `service_diagram.mmd`
