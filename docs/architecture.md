# Architecture (Task 0.1)

## Services and responsibilities

| Service | Responsibility |
|---------|----------------|
| Backoffice | Authenticated web application for internal users. Common users manage the stock of their own branch; the admin manages users. |
| Relational database | Stores users, branches and stock quantities. |
| Product API | External, read-only source of product data, provided as a Docker container. |
| Product MCP server | Gives the AI agent tools to list products and get product details from the Product API, and read-only access to stock. |
| AI Query Service | Independent backend that answers natural-language questions from the Client Web Interface using an AI agent. |
| Client Web Interface | Public page where anonymous users ask questions about products and stock. |

## Service diagram

    Employees and admin                     Customers
        |                                       |
        | HTTP, after login                     | HTTP
        v                                       v
    +---------------------+              +------------------------+
    | BACKOFFICE          |              | CLIENT WEB INTERFACE   |
    +---------------------+              +------------------------+
        |            |                          |
        | SQLAlchemy | HTTP                     | REST
        |            |                          v
        |            |                   +------------------------+
        |            |                   | AI QUERY SERVICE       |
        |            |                   +------------------------+
        |            |                          |
        |            |                          | MCP (stdio)
        |            |                          v
        |            |                   +------------------------+
        |            |                   | PRODUCT MCP SERVER     |
        |            |                   +------------------------+
        |            v                       |              |
        |    +---------------------+   HTTP  |              |
        |    | PRODUCT API         |<--------+              |
        |    +---------------------+                        |
        v                                                   |
    +---------------------+                                 |
    | DATABASE            |<--------------------------------+
    +---------------------+          read-only

## How the services communicate

| From | To | How |
|------|----|-----|
| Employees and admin | Backoffice | HTTP, server-rendered pages, after login |
| Backoffice | Database | SQLAlchemy (read and write) |
| Backoffice | Product API | HTTP requests, JSON responses |
| Customers | Client Web Interface | HTTP |
| Client Web Interface | AI Query Service | REST |
| AI Query Service | Product MCP server | MCP over stdio |
| Product MCP server | Product API | HTTP requests, JSON responses |
| Product MCP server | Database | read-only queries on branches and stock |

## Data stored locally

- Users: username, password hash, role, branch, deleted status.
- Branches.
- Stock: branch, product identifier, quantity.

## Data from the Product API

- Product names, descriptions, prices, images and all other product
  metadata.

Stock is linked to a product only by its Product API identifier.

## How the AI agent accesses product and stock information

The agent only uses the tools of the Product MCP server:

- Product tools call the Product API to list products and get product
  details.
- Read-only stock tools read the branches and stock tables. They never
  write and never read users.
