# Authentication and Authorization

## Authentication

- `POST /login` in `backoffice/routes/auth.py` finds the user by username.
- The login is refused if the user does not exist, is soft-deleted, or the password does not match. All three cases show the same message.
- On success, only the user's id is stored in the Flask session.
- Before every request, `backoffice/app.py` loads the user again from the database, so a soft-deleted user is logged out at once.
- Every Backoffice route except the login page requires a logged-in user. Anonymous visitors are sent to the login page.
- `GET /logout` clears the session and goes back to the login page.

## Session or Token

- Selected: session, using Flask's session cookie signed with `SECRET_KEY`.
- Why: the Backoffice pages are served by the same application, so the browser sends the cookie automatically. Tokens suit separate API clients and need extra work to store and send them.

## Password Storage

- Mechanism: Argon2id with `argon2-cffi`, in `backoffice/services/security.py`.
- Hashing: `PasswordHasher().hash(password)` creates a random salt, hashes the password slowly using a lot of memory, and returns one string with the settings, the salt and the hash. Only this string is stored.
- Verification: `PasswordHasher().verify(stored_hash, password)` reads the salt and settings from the stored string, hashes the typed password the same way and compares. The original password is never recovered.
- Why it is appropriate: the random salt gives equal passwords different hashes, and the slow, memory-hungry hashing makes guessing stolen hashes very expensive.
- Why plain SHA256 is not enough: it is built to be fast, so attackers can try billions of guesses per second, and without a salt equal passwords give equal hashes.

## Role-Based Authorization

- Admin: can manage users; cannot manage stock.
- Common user: can manage the stock of their own branch only; cannot manage users.

Enforced on the backend:

1. `admin_required` and `common_required` in `backoffice/routes/auth.py` answer `403` to the wrong role. User-management routes must use `admin_required`, and stock routes must use `common_required`.
2. `add_stock` and `remove_stock` in `backoffice/services/stock_rules.py` refuse non-common users and always use the logged-in user's own branch, so the admin cannot change stock even through a route without a decorator.
3. The database keeps the admin without a branch.
