# Database

## Overview

- Product names, descriptions, prices, images and metadata are not stored.
- Stock keeps only the product's identifier from the Product API.

## Tables

### Branches

- id: integer, primary key.
- name: text, required, unique.

### Users

- id: integer, primary key.
- username: text, required, unique.
- password_hash: text, Argon2id hash, never the plain password.
- role: text, `admin` or `common`.
- branch_id: integer, foreign key to branches; empty for the admin, required for a common user.
- is_deleted: boolean, soft delete; the row is kept and the user cannot log in.

### Stock

- id: integer, primary key.
- branch_id: integer, required, foreign key to branches.
- product_id: integer, the product's `id` in the Product API.
- quantity: integer, required, never below 0.

## Relationships

- One branch has many users; a common user belongs to exactly one branch.
- One branch has many stock rows; there is one row per branch and product.

## Database Rules

- `CHECK (quantity >= 0)`: stock can never be negative.
- `CHECK role IN ('admin', 'common')`.
- `CHECK (role = 'admin' AND branch_id IS NULL) OR (role = 'common' AND branch_id IS NOT NULL)`: a common user has exactly one branch; the admin has none and is not linked to stock.
- `UNIQUE (branch_id, product_id)`: one stock row per product per branch.
- Foreign keys: users and stock can only point to an existing branch.
- Soft delete: users are never removed, so their stock records are kept.

## Stock Validation Rules

Every stock change goes through `add_stock` or `remove_stock` in `backoffice/services/stock_rules.py`. They check that:

1. The user is a common user; the admin cannot manage stock.
2. The branch is the logged-in user's own branch and it exists. The branch is never taken from the request.
3. The quantity and the product id are positive whole numbers.
4. A removal never takes more than is available. The check and the subtraction are a single SQL `UPDATE ... WHERE quantity >= n`, so stock cannot go negative even when two people act at the same time.
5. When adding, the product exists in the Product API. If the API cannot be reached, the operation is refused.

Why there: one module holds all the rules, so every Backoffice page uses the same checks. The database rules above stop anything that gets past them.

## Initial Data

- `backoffice/init_db.py` creates the tables, the `admin` user, three branches (Riyadh, Jeddah, Dammam) and sample stock with Product API ids.
- The admin password comes from `ADMIN_PASSWORD` in `.env` and is stored only as an Argon2id hash.
- Running the script again adds nothing.
