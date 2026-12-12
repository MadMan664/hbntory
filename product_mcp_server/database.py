import os
import sqlite3
from pathlib import Path
from contextlib import closing

from dotenv import load_dotenv
from sqlalchemy.engine import make_url


ROOT = Path(__file__).resolve().parent.parent
BACKOFFICE = ROOT / "backoffice"

load_dotenv(BACKOFFICE / ".env")


def get_db_path():
    database_url = os.getenv(
        "DATABASE_URL",
        "sqlite:///" + str(BACKOFFICE / "hbntory.db")
    )

    url = make_url(database_url)

    if url.get_backend_name() != "sqlite":
        raise ValueError("Only SQLite is supported")

    if not url.database or url.database == ":memory:":
        raise ValueError("A database file is required")

    path = Path(url.database)

    if not path.is_absolute():
        path = BACKOFFICE / path

    return path.resolve()


def read_inventory():
    """Read branches and stock without modifying the database."""

    db_uri = get_db_path().as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(db_uri, uri=True, timeout=5)
    ) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                b.id AS branch_id,
                b.name AS branch_name,
                s.product_id,
                s.quantity
            FROM branches b
            LEFT JOIN stock s
                ON b.id = s.branch_id
            ORDER BY b.id, s.product_id
        """).fetchall()

        branches = {}

        for row in rows:
            branch_id = row["branch_id"]

            if branch_id not in branches:
                branches[branch_id] = {
                    "id": branch_id,
                    "name": row["branch_name"],
                    "stock": {}
                }

            if row["product_id"] is not None:
                branches[branch_id]["stock"][
                    row["product_id"]
                ] = row["quantity"]

        return list(branches.values())

