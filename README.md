<div align="center">

# HBntory

**Multi-branch inventory management with a tool-connected AI assistant.**

A Holberton School integrative project that brings together secure stock operations, an external product catalog, and natural-language inventory queries through the Model Context Protocol (MCP).

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-stdio-635BFF?style=flat-square)
![OpenAI](https://img.shields.io/badge/OpenAI-Responses_API-412991?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-E2E-2EAD33?style=flat-square)

[Overview](#overview) · [Architecture](#architecture) · [Getting started](#getting-started) · [API reference](#api-reference) · [Testing](#testing) · [Team](#team)

</div>

---

## Overview

HBntory is an inventory system for a company operating across multiple physical branches. Staff manage stock through an authenticated Backoffice, while customers can ask questions about products, prices, and stock availability using a public-facing conversational interface.

The project separates **product catalog data** from **inventory data**. An external, read-only supplier API owns product metadata; HBntory owns local stock quantities, users, and branches. An AI agent connects these two sources through a restricted MCP toolset instead of receiving direct write access to the database.

### Key capabilities

| Area | Capabilities |
| :--- | :--- |
| Backoffice | Session-based authentication, role-based authorization, branch-specific stock management |
| Administration | Create, edit, and soft-delete employee accounts; assign employees to branches |
| Inventory | Add, remove, and check stock; validate product IDs and quantities; prevent negative stock |
| Product catalog | Search and retrieve product information from the external Product API |
| AI assistant | Answer product, price, branch availability, and shopping-list questions |
| Shopping lists | Identify suitable individual branches, suggest multi-branch allocations, and report shortages |
| Reliability | Input validation, bounded tool calls, external API error handling, and local integration tests |

### User roles

| Capability | Admin | Employee (`common`) | Customer |
| :--- | :---: | :---: | :---: |
| Manage employee accounts | Yes | — | — |
| View own branch stock | — | Yes | — |
| Add / remove own branch stock | — | Yes | — |
| Query products and availability via public assistant | Yes* | Yes* | Yes* |

\* The customer interface does not require a Backoffice account. The AI assistant has no inventory write tools.

## Architecture

```mermaid
flowchart TB
    Staff["Employees / Admin"] -->|Authenticated HTTP| BO["Backoffice · Flask / Jinja :5000"]
    Customer["Customer"] --> WEB["Client Web · HTML / CSS / JS :5500"]
    WEB -->|REST / JSON| AI["AI Query Service · Flask :5002"]
    AI <-->|Responses API / tool calls| LLM["OpenAI"]
    AI <-->|MCP over stdio| MCP["Product MCP Server"]
    BO -->|SQLAlchemy · read / write| DB[("SQLite · inventory")]
    MCP -->|Read-only SQL| DB
    BO -->|HTTP / JSON| CAT["External Product API :5001"]
    MCP -->|HTTP / JSON| CAT
```

### Service boundaries

| Component | Technology | Default address | Responsibility |
| :--- | :--- | :--- | :--- |
| Backoffice | Flask, Jinja, SQLAlchemy | `http://127.0.0.1:5000` | Authentication, employee administration, stock operations |
| Product API | External Docker service | `http://localhost:5001` | Read-only catalog and prices |
| AI Query Service | Flask, OpenAI SDK | `http://127.0.0.1:5002` | JSON endpoint and agent orchestration |
| Client Web | HTML, CSS, vanilla JavaScript | `http://127.0.0.1:5500` | Public conversational interface |
| Product MCP Server | Python, MCP SDK v2 | stdio (no HTTP port) | Restricted catalog and stock tools |
| Database | SQLite | `backoffice/hbntory.db` | Users, branches, and inventory quantities |

The AI service launches the MCP server as a subprocess using the active Python interpreter. There is no fifth HTTP service to start manually.

### How a customer question is answered

```mermaid
sequenceDiagram
    actor C as Customer
    participant W as Client Web
    participant A as AI Query Service
    participant O as OpenAI
    participant M as MCP Server
    participant D as SQLite
    participant P as Product API
    C->>W: Ask about a product
    W->>A: POST /ask
    A->>M: Start stdio session and discover tools
    A->>O: Question + allowed tool schemas
    O-->>A: Function call
    A->>M: Execute allowed tool
    opt Catalog details required
        M->>P: GET product information
        P-->>M: Catalog data
    end
    opt Inventory required
        M->>D: Read branches / stock
        D-->>M: Current quantities
    end
    M-->>A: Tool result
    A->>O: Function call output
    O-->>A: Final natural-language answer
    A-->>W: JSON answer
    W-->>C: Display response
```

The agent can perform additional tool-call rounds when necessary, within a configured limit. Each question is independent; conversation history is not persisted.

## Technology stack

| Layer | Stack |
| :--- | :--- |
| Backend | Python, Flask |
| Backoffice frontend | Jinja templates, HTML, CSS |
| Customer frontend | HTML, CSS, JavaScript |
| Database & ORM | SQLite, SQLAlchemy |
| Authentication | Flask signed sessions, Argon2id (`argon2-cffi`) |
| AI | OpenAI Responses API, configurable model |
| Tool protocol | Model Context Protocol SDK v2, stdio transport |
| HTTP integration | Requests, Flask-CORS |
| Configuration | python-dotenv |
| External service runtime | Docker Compose |
| End-to-end testing | Playwright (Microsoft Edge channel) |

## Repository structure

```text
hbntory/
├── backoffice/                 # Staff-facing application
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Environment configuration
│   ├── db.py                   # Database engine and sessions
│   ├── models.py               # SQLAlchemy models
│   ├── init_db.py              # Database initialization and seed data
│   ├── routes/                 # Authentication, administration, stock
│   ├── services/               # Security, stock rules, catalog integration
│   ├── templates/              # Jinja pages
│   ├── static/                 # Styles
│   └── requirements.txt
├── client_web/                 # Public customer interface
│   ├── index.html
│   ├── script.js
│   └── style.css
├── product_mcp_server/         # Catalog and read-only inventory tools
│   ├── server.py
│   ├── product_tools.py
│   ├── stock_tools.py
│   ├── database.py
│   ├── test_mcp.py
│   ├── test_stock.py
│   └── requirements.txt
├── ai_service/                 # AI agent and REST interface
│   ├── app.py
│   ├── agent.py
│   ├── config.py
│   ├── test_agent.py
│   ├── test_connection.py
│   ├── .env.example
│   └── requirements.txt
├── tests/                      # Local end-to-end testing
│   ├── integration_test.py
│   └── requirements.txt
├── docs/                       # Architecture, decisions, and test reports
└── README.md
```

## Getting started

The instructions below target local development. All four HTTP services should remain running simultaneously. Use a single virtual environment for the Backoffice, AI service, and MCP server so the subprocess can access its dependencies.

### 1. Prerequisites

- Python 3 (a Python 3.14 environment was used in the recorded local integration test; use a version compatible with all dependencies, including MCP v2).
- Git and Docker with the Docker Compose plugin (Docker Desktop on Windows is suitable).
- An OpenAI API key and access to the configured model. API usage may incur charges.
- Microsoft Edge for the existing Playwright end-to-end script (optional for normal application use).
- Local ports `5000`, `5001`, `5002`, and `5500` available.

### 2. Clone the repositories

From a common parent directory (for example, `Projects`):

```bash
git clone https://github.com/MadMan664/hbntory.git
git clone https://github.com/hbtn-edu/hbntory-products-api.git
cd hbntory
```

### 3. Create a virtual environment and install dependencies

**Windows / PowerShell**

```powershell
python -m venv backoffice/venv
.\backoffice\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv backoffice/venv
source backoffice/venv/bin/activate
```

With the environment active, run these commands from the repository root:

```bash
python -m pip install --upgrade pip
python -m pip install -r backoffice/requirements.txt -r product_mcp_server/requirements.txt -r ai_service/requirements.txt
```

### 4. Configure environment variables

Create `backoffice/.env` using the following template. Replace the placeholders with your own local values. Do not commit the file.

```dotenv
ADMIN_PASSWORD=replace_with_a_unique_local_password
SECRET_KEY=replace_with_a_random_secret
PRODUCT_API_URL=http://localhost:5001
```

Generate a random session secret if needed:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

By default, both the Backoffice and MCP tools use `backoffice/hbntory.db`. To override it, set `DATABASE_URL` in `backoffice/.env` to a SQLite file URL with an absolute path. Both services must point to the same database file. The MCP database reader does not support other database engines or in-memory SQLite.

Create `ai_service/.env` by copying the tracked example:

```powershell
# Windows / PowerShell
Copy-Item ai_service/.env.example ai_service/.env
```

```bash
# macOS / Linux
cp ai_service/.env.example ai_service/.env
```

Edit the copied file:

```dotenv
AI_API_KEY=replace_with_your_openai_api_key
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-5.4-mini
```

The configured model is the project's default; use an accessible Responses API model that supports function calling and the response options used by the agent.

| Variable | Location | Purpose |
| :--- | :--- | :--- |
| `ADMIN_PASSWORD` | Backoffice | Required to initialize the database and seed the administrator |
| `SECRET_KEY` | Backoffice | Signs Flask sessions; set a stable, random value for local development |
| `DATABASE_URL` | Backoffice | Optional absolute SQLite file URL; shared with MCP |
| `PRODUCT_API_URL` | Backoffice | Catalog endpoint used by both Backoffice and MCP |
| `AI_API_KEY` | AI service | Required provider credential |
| `AI_BASE_URL` | AI service | Provider endpoint; defaults to OpenAI |
| `AI_MODEL` | AI service | Model identifier |

> [!IMPORTANT]
> Never commit actual API keys, passwords, `.env` files, local databases, or virtual environments. The tracked `ai_service/.env.example` must contain no real credentials.

### 5. Initialize the database

From the HBntory root, with the virtual environment active:

```bash
python backoffice/init_db.py
```

This creates the database tables, the `admin` user, three branches, and sample stock. Re-running the initializer against the already seeded database does not duplicate the seed records or reset the admin password.

### 6. Start the services

Open separate terminal windows. For the Backoffice and AI service, activate the virtual environment in each new terminal using the command from step 3.

**Terminal 1 — External Product API** (from the sibling catalog repository)

```bash
cd ../hbntory-products-api
docker compose up --build -d
```

**Terminal 2 — Backoffice** (from the HBntory root)

```bash
python -m flask --app backoffice/app.py run --port 5000
```

**Terminal 3 — AI Query Service** (from the HBntory root)

```bash
python ai_service/app.py
```

**Terminal 4 — Client Web Interface** (from the HBntory root)

```bash
python -m http.server 5500 --bind 127.0.0.1 --directory client_web
```

> [!NOTE]
> The MCP server starts automatically when the AI service processes a question. Keep the four services running while testing. The external catalog belongs to a separate repository and is not bundled into HBntory.

### 7. Open the application

| Interface | URL |
| :--- | :--- |
| Backoffice login | [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) |
| Customer assistant | [http://127.0.0.1:5500](http://127.0.0.1:5500) |
| Product API health | [http://127.0.0.1:5001/health](http://127.0.0.1:5001/health) |
| AI service health | [http://127.0.0.1:5002/health](http://127.0.0.1:5002/health) |

Log in as `admin` using the password configured during initialization. Create a common employee assigned to a branch, then sign in as that employee to manage its stock. The admin intentionally cannot access the employee stock page.

## Usage examples

Try these questions in the customer interface:

- “What is the price of product ID 1?”
- “Which branches have the Holberton Student Laptop 14 in stock?”
- “What products are available in Riyadh?”
- “Can I get three units of product 1 and four units of product 6 from one branch?”
- “I need twelve units of product 1. Which branches can fulfill my order?”
- “Do you have 100 units of product 1?”

Questions can be asked in the customer's language. Actual answers depend on current data and model behavior.

### Seed inventory

The following quantities are created on the first initialization. They are demonstration data, not fixed production values.

| Product ID | Example product | Riyadh | Jeddah | Dammam | Total |
| :---: | :--- | ---: | ---: | ---: | ---: |
| 1 | Laptop | 10 | 5 | 0 | 15 |
| 3 | Monitor | 5 | 0 | 10 | 15 |
| 6 | Keyboard | 0 | 12 | 7 | 19 |
| 8 | Mouse | 20 | 8 | 15 | 43 |

## API reference

### AI Query Service

Base URL: `http://127.0.0.1:5002`

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Confirms that the HTTP service is responding |
| `POST` | `/ask` | Processes one independent natural-language question |

**Health response — HTTP 200**

```json
{
  "status": "ok",
  "service": "HBntory AI Query Service"
}
```

**Request**

```json
{
  "question": "What is the available quantity of product ID 1 in Riyadh?"
}
```

```bash
curl -X POST http://127.0.0.1:5002/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the available quantity of product ID 1 in Riyadh?"}'
```

**PowerShell equivalent**

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5002/ask `
  -Method Post -ContentType 'application/json' `
  -Body (@{ question = 'What is the available quantity of product ID 1 in Riyadh?' } | ConvertTo-Json)
```

**Illustrative response — HTTP 200 (initial seed data)**

```json
{
  "answer": "Product ID 1 has 10 units available in Riyadh."
}
```

The answer text is generated by the model and is not a fixed response schema beyond the `answer` field.

| Status | Meaning |
| :--- | :--- |
| `200` | Answer returned; may also explain missing stock or unavailable data |
| `400` | Invalid JSON, missing / blank question, or question exceeding 1,000 characters |
| `413` | Request body exceeds the 16 KiB limit |
| `503` | An unhandled AI service failure prevents an answer |

The `/ask` endpoint permits browser CORS requests from `http://localhost:5500` and `http://127.0.0.1:5500`. A healthy `/health` response is not a full dependency readiness check.

### Backoffice routes

These are server-rendered application routes, not a public JSON API. Protected routes require a valid session; requests using the wrong role receive HTTP 403.

| Method | Route | Access |
| :--- | :--- | :--- |
| GET / POST | `/login` | Public |
| GET | `/logout` | Authenticated |
| GET | `/` | Authenticated; redirects based on role |
| GET | `/admin/users` | Admin |
| GET / POST | `/admin/users/new` | Admin |
| GET / POST | `/admin/users/<user_id>/edit` | Admin |
| POST | `/admin/users/<user_id>/delete` | Admin; soft delete |
| GET | `/stock` | Employee |
| GET | `/stock/check?product_id=1` | Employee |
| POST | `/stock/add` | Employee |
| POST | `/stock/remove` | Employee |

Stock mutation forms accept `product_id` and `quantity`. The branch is obtained from the authenticated user, never from a client-supplied branch ID.

### External catalog integration

HBntory consumes `GET /api/v1/products` (including `q`, `limit`, and `offset`) and `GET /api/v1/products/{product_id}`. It does not write to the catalog service. See the [upstream Product API documentation](https://github.com/hbtn-edu/hbntory-products-api) for its full contract.

## MCP tool reference

Five allowlisted tools are exposed to the AI agent through MCP over stdio.

| Tool | Arguments | Purpose |
| :--- | :--- | :--- |
| `list_products` | `query=""`, `limit=20`, `offset=0` | Search or paginate the external catalog |
| `get_product_details` | `product_id: int` | Retrieve product metadata and price |
| `get_product_stock` | `product_id: int` | Return available quantities across branches and total stock |
| `get_branch_stock` | `branch_name: str` | Return in-stock product IDs and quantities for one branch |
| `check_shopping_list` | `items: list[dict[str, int]]` | Evaluate fulfillment for requested product quantities |

The product list accepts a page size of 1–100 and a non-negative offset. Product IDs and requested quantities must be positive integers. Shopping-list items use the following structure:

```json
{
  "items": [
    {"product_id": 1, "quantity": 12}
  ]
}
```

### Shopping-list fulfillment

The tool aggregates duplicate product IDs, verifies products, and checks whether one branch can fulfill the entire list. If none can, it checks combined availability and returns a feasible allocation or explicit shortages.

| Status | Meaning |
| :--- | :--- |
| `single_branch_available` | One or more branches can independently fulfill the list |
| `multiple_branches_required` | Combined stock is sufficient; a branch allocation is returned |
| `insufficient_stock` | One or more items lack sufficient total stock |

The multi-branch allocation is a simple greedy strategy, not a guaranteed minimum-branch optimization. It does not reserve inventory.

## Data model

```mermaid
erDiagram
    BRANCHES o|--o{ USERS : assigns
    BRANCHES ||--o{ STOCK : contains
    BRANCHES {
        int id PK
        string name UK
    }
    USERS {
        int id PK
        string username UK
        string password_hash
        string role
        int branch_id FK
        boolean is_deleted
    }
    STOCK {
        int id PK
        int branch_id FK
        int product_id
        int quantity
    }
```

The database contains no local products table: `stock.product_id` references an identifier in the external catalog, not a local foreign key. One stock row is allowed per branch/product pair.

Key invariants include non-negative stock, valid user roles, unique usernames and branch names, and branch membership for common employees. An administrator has no assigned branch. Stock subtraction uses a conditional SQL update to prevent a removal from taking the quantity below zero.

## Security and reliability

HBntory implements the following safeguards within its local MVP scope:

- **Authentication:** passwords are stored as salted Argon2id hashes, not plaintext. Flask uses signed sessions; deleted users are rejected on subsequent requests.
- **Authorization:** admin and employee routes enforce distinct roles, and stock changes are scoped to the current employee's branch.
- **Restricted AI access:** the agent receives only five allowlisted MCP tools; stock queries open SQLite in read-only mode and query only branches and stock.
- **Input and resource limits:** positive integer stock validation, request body and question length limits, an eight-round agent limit, and a 1,200-token maximum per model response.
- **Dependency failures:** catalog requests use timeouts and structured errors; the AI service handles unexpected failures with a generic error response.
- **Credential isolation:** local `.env` files and SQLite database files are excluded from version control. The model request uses `store=False`; this is not a blanket guarantee of zero provider-side retention.

The agent is instructed to use tools for factual product and inventory answers, avoid inventing data, and decline out-of-scope questions. These instructions reduce risk but do not guarantee perfect model behavior.

> [!WARNING]
> This is a local educational MVP, not a production-hardened deployment. Before exposing it publicly, add appropriate CSRF protection, rate limits, production-grade serving, HTTPS, secure cookie settings, monitoring, and deployment-specific access controls.

## Testing

Use the shared virtual environment and run commands from the repository root. The catalog and initialized database must be available for tests that query them.

### MCP and agent checks

```bash
# Catalog tool discovery and sample calls (inspect printed results)
python product_mcp_server/test_mcp.py

# Stock tool assertions (expects the original seed inventory)
python product_mcp_server/test_stock.py

# Verify provider connectivity
python ai_service/test_connection.py

# Interactive AI agent checks; type exit to quit
python ai_service/test_agent.py
```

### Automated end-to-end tests

Install the test dependencies:

```bash
python -m pip install -r tests/requirements.txt
```

Start all four HTTP services, install Microsoft Edge if it is not already present, and run:

```bash
python tests/integration_test.py
```

The script can use an existing Riyadh employee via `TEST_EMPLOYEE_USERNAME` and `TEST_EMPLOYEE_PASSWORD` environment variables. If they are not provided or cannot be used, it attempts to create a temporary employee using `ADMIN_PASSWORD` from the environment or `backoffice/.env`.

> [!CAUTION]
> Run the end-to-end script only against a disposable local development environment. It temporarily changes stock and stops the Docker container `hbntory-external-products-api`. It attempts to restore the original stock, restart the catalog, and soft-delete any temporary employee. Do not run concurrent stock operations, and inspect any cleanup warnings.

### Recorded integration results

The team recorded these results during local integration testing before the final merge:

| Scenario | Observed result | Status |
| :--- | :--- | :---: |
| Initial Riyadh stock, product 1 | 10 units | Passed |
| Add five units through Backoffice | Assistant reports 15 units | Passed |
| Remove five units | Assistant reports 10 units | Passed |
| Catalog outage | Assistant reports `UNAVAILABLE` | Passed |
| Catalog recovery | Service restarted and health restored | Passed |

```text
RESULT: 2 / 2 tests passed
PASS: Live stock update and restoration
PASS: Product API outage and recovery
```

These are recorded local results, not a CI status badge. The test script's credential handling was updated afterward; rerun the current script from `main` to verify the final merged version. Model-dependent assertions may require investigation if the model's output format varies.

## Troubleshooting

| Symptom | What to check |
| :--- | :--- |
| `ERR_CONNECTION_REFUSED` | Confirm that the corresponding service is running on the expected port |
| Backoffice returns `403 Forbidden` | Use the correct role: admin for users, employee for stock |
| AI startup fails because of a missing key | Create `ai_service/.env` and set `AI_API_KEY` |
| Product information unavailable | Verify Docker and `http://127.0.0.1:5001/health` |
| Inventory database unavailable | Initialize SQLite and verify both services use the same absolute database path |
| MCP import or startup error | Activate the shared environment and install all three service requirements |
| Browser cannot call `/ask` | Serve the client on port 5500 and verify AI service port 5002 |
| Playwright cannot launch Edge | Install Microsoft Edge or review the test browser configuration |
| Stock tests fail after manual changes | Run against the original seeded inventory; do not reset a database containing needed data |
| Literal `**` appears in answers | The current client displays plain text; safe Markdown rendering is a known improvement |

## Design decisions and limitations

| Decision | Rationale / trade-off |
| :--- | :--- |
| Server-rendered Backoffice | Keeps staff workflows and authorization in one Flask application |
| REST for customer questions | Simple request/response integration; no streaming |
| MCP over stdio | No extra network listener; requires the MCP process to run alongside the AI service |
| Custom read-only stock tools | Limits the AI to supported inventory queries instead of arbitrary SQL |
| SQLite | Simple local setup; the current MCP reader supports SQLite files only |

The current MVP does not include persistent conversation history, stock reservation, checkout, optimal branch routing, a full-stack Docker Compose deployment, or production-grade public hosting. Safe Markdown rendering and final merged-version verification remain improvement / delivery items.

## Documentation

| Document | Contents |
| :--- | :--- |
| [Architecture](docs/architecture.md) | Service responsibilities and communication |
| [MVP scope](docs/mvp.md) | Initial feature priorities |
| [Decision record](docs/decision_record.md) | Technical choices and trade-offs |
| [Database](docs/database.md) | Schema and stock validation rules |
| [Authentication](docs/auth.md) | Sessions, password storage, and roles |
| [Service diagram](docs/service_diagram.mmd) | Original Mermaid architecture source |
| [MCP tests](docs/mcp_tests.md) | Catalog and inventory tool test reports |
| [AI tests](docs/ai_tests.md) | Agent behavior and reliability checks |
| [Integration tests](docs/integration_tests.md) | Recorded end-to-end scenarios |

## Team

Built collaboratively as a three-member Holberton School integrative project.

| Responsibility | Contributor |
| :--- | :--- |
| Database, authentication, authorization, and inventory rules | Member 1 |
| Backoffice workflows and customer web interface | Member 2 — [rakanjazzar-eng](https://github.com/rakanjazzar-eng) |
| Product MCP server, stock tools, AI agent, AI REST service, and integration testing | Member 3 — [Zaslse](https://github.com/Zaslse) |

See the [repository contributors](https://github.com/MadMan664/hbntory/graphs/contributors) and [pull requests](https://github.com/MadMan664/hbntory/pulls?q=is%3Apr) for contribution history.

## Acknowledgments and license

HBntory was developed for Holberton School. The supplier catalog is provided by the separate [HBntory External Product API](https://github.com/hbtn-edu/hbntory-products-api) student asset repository.

No license file is currently included in this repository. Do not assume an open-source license applies; refer to the repository owners for permissions beyond applicable default rights.

---

<div align="center">

**HBntory** · Inventory operations meet natural-language intelligence.

Built for the Holberton School integrative project.

</div>
