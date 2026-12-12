# Backoffice and Client Interfaces

This document explains the user interfaces of HBntory (Tasks 3 and 6): how they are built, how they talk to the backend, and how they keep the rules.

## Approach: Server-Side Rendering

- Selected: Server-Side Rendering with Flask and Jinja2 templates.
- How it works: every page is a Flask route that checks the user, reads the database, and returns finished HTML. Every form posts back to a Flask route, which validates the data, changes the database, and redirects.
- Why:
  - One application builds the pages and enforces permissions, so there is one place for the rules.
  - Almost no JavaScript is needed in the Backoffice, so there is no separate frontend to build, and nothing in the browser can skip the checks.
  - It fits the small number of pages this project needs.
- Trade-off: every action reloads the page, and the interface is tied to the backend. A separate REST API with a JavaScript frontend would allow a more dynamic interface, but adds a second application and more code to secure.

## Pages

All pages share `templates/base.html`: a top bar with the app name, a link to the user's main page, the user's name and branch, and **Log out**. Success messages are green and errors are red.

| Page | Template | Who | What it does |
|---|---|---|---|
| Login | `login.html` | Anyone | Username and password form. Wrong credentials and deleted users get the same error. |
| Stock | `employee.html` | Common user | Shows the user's branch, the products in stock with their names, and forms to check, add and remove stock. |
| Users | `admin_users.html` | Admin | Lists common users with their branch and status (Active or Deleted), with Edit and Delete actions. |
| Create / edit user | `user_form.html` | Admin | Username, password and branch. When editing, an empty password keeps the current one. |

After login, `/` sends the admin to **Users** and a common user to **Stock**.

## Routes

| Route | Method | Allowed | Purpose |
|---|---|---|---|
| `/login` | GET, POST | Anyone | Show the form, check the credentials |
| `/logout` | GET | Logged in | End the session |
| `/` | GET | Logged in | Redirect to the user's main page |
| `/stock` | GET | Common user | Stock page of the user's branch |
| `/stock/check` | GET | Common user | Quantity of one product in the user's branch |
| `/stock/add` | POST | Common user | Add units, then redirect to `/stock` |
| `/stock/remove` | POST | Common user | Remove units, then redirect to `/stock` |
| `/admin/users` | GET | Admin | List common users |
| `/admin/users/new` | GET, POST | Admin | Create a common user |
| `/admin/users/<id>/edit` | GET, POST | Admin | Change username, password or branch |
| `/admin/users/<id>/delete` | POST | Admin | Soft-delete a user |

Routes for one role are protected with `@common_required` or `@admin_required` (`routes/auth.py`). Any other user gets **403 Forbidden**, even when they type the URL by hand. Anonymous visitors are sent to the login page.

## Stock Operations (Task 3.1)

- **Branch**: always `g.user.branch_id`, the branch of the logged-in user. No form sends a branch, so a common user cannot reach another branch.
- **Add and remove**: the routes call `add_stock` and `remove_stock` in `services/stock_rules.py`, which check that the quantity is a positive whole number, that stock never goes below zero, and that the product exists in the Product API. A refused change shows the reason in red, for example "Not enough stock: only 5 available".
- **Redirect after a change**: after adding or removing, the route saves the message with `flash()` and redirects to `/stock`. Refreshing the page then reloads the list and does not repeat the change.
- **List**: only products with a quantity above zero are shown.

## User Management (Task 3.2)

- The admin can list, create and edit common users, change their password and branch, and soft-delete them (`routes/admin.py`).
- The form checks that the username is not empty and not taken, that the branch exists, and that a new user has a password.
- Passwords are hashed with Argon2id (`services/security.py`) before they are saved.
- Soft delete sets `is_deleted = True`. The user can no longer log in, and their branch's stock is not touched.
- The admin user cannot be edited or deleted from these pages, and no other admin can be created.

## Product API Integration (Task 3.3)

- `list_products()` in `services/product_api.py` gets the product list from `GET /api/v1/products` and returns `{id: name}`.
- The stock table shows each product's name next to its id, and the forms use a product selector built from the same list, so the user picks a product by name.
- The database keeps only the product id. Names are fetched each time the page is shown.
- If the Product API is unreachable, the page still works: it shows product ids instead of names and a note that the API is unavailable. Adding stock is refused in that case, because the product id cannot be checked.

## Client Web Interface (Task 6)

- A public chat page in `client_web/` (plain HTML, CSS and JavaScript), with no login. Each question is independent.
- It sends `POST http://localhost:5002/ask` with `{"question": "..."}` and shows `answer` from the reply. Any status other than 200, or no connection, shows a red error message.
- While waiting it shows "Thinking..." and disables the input, the Send button and the example buttons, so only one question is sent at a time.
- Answers may contain simple Markdown. The page escapes HTML first, then shows `**bold**` as bold and lines starting with `*` or `-` as bullets, so an answer can never add HTML to the page.
- Four example buttons cover the supported question types: product details, products in a branch, a product across branches, and a shopping list.
- The page must be served from `http://127.0.0.1:5500` (see the README), because the AI Query Service only accepts requests from that origin (CORS).
