import sqlite3

from sqlalchemy.exc import ArgumentError

from database import read_inventory
from product_tools import get_product_details


def load_inventory():
    try:
        return read_inventory()

    except (sqlite3.Error, ValueError, ArgumentError, OSError):
        return {"error": "Stock database is unavailable"}


def positive_integer(value):
    return type(value) is int and value > 0


def get_product_stock(product_id):
    """Find available stock for a product across branches."""

    if not positive_integer(product_id):
        return {"error": "Invalid product ID"}

    product = get_product_details(product_id)

    if "error" in product:
        return product

    inventory = load_inventory()

    if isinstance(inventory, dict):
        return inventory

    available = []

    for branch in inventory:
        quantity = branch["stock"].get(product_id, 0)

        if quantity > 0:
            available.append({
                "branch": branch["name"],
                "quantity": quantity
            })

    return {
        "product_id": product_id,
        "product_name": product["name"],
        "total_quantity": sum(
            item["quantity"] for item in available
        ),
        "branches": available
    }


def get_branch_stock(branch_name):
    """List available products in a specific branch."""

    if not branch_name.strip():
        return {"error": "Branch name is required"}

    inventory = load_inventory()

    if isinstance(inventory, dict):
        return inventory

    for branch in inventory:

        if branch["name"].casefold() == branch_name.strip().casefold():

            products = [
                {
                    "product_id": product_id,
                    "quantity": quantity
                }
                for product_id, quantity in branch["stock"].items()
                if quantity > 0
            ]

            return {
                "branch": branch["name"],
                "products": products
            }

    return {"error": "Branch not found"}


def check_shopping_list(items):
    """Check whether one or multiple branches can fulfill a list."""

    if not isinstance(items, list) or not items:
        return {"error": "Shopping list cannot be empty"}

    required = {}

    for item in items:

        if not isinstance(item, dict):
            return {"error": "Invalid shopping list item"}

        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if not positive_integer(product_id):
            return {"error": "Invalid product ID"}

        if not positive_integer(quantity):
            return {"error": "Invalid quantity"}

        required[product_id] = (
            required.get(product_id, 0) + quantity
        )

    for product_id in required:

        product = get_product_details(product_id)

        if "error" in product:
            return {
                "error": product["error"],
                "product_id": product_id
            }

    inventory = load_inventory()

    if isinstance(inventory, dict):
        return inventory

    # Find branches that can fulfill everything.
    matching_branches = []

    for branch in inventory:

        if all(
            branch["stock"].get(product_id, 0) >= quantity
            for product_id, quantity in required.items()
        ):
            matching_branches.append(branch["name"])

    if matching_branches:
        return {
            "status": "single_branch_available",
            "branches": matching_branches
        }

    # Check total stock across all branches.
    shortages = []

    for product_id, quantity in required.items():

        total = sum(
            branch["stock"].get(product_id, 0)
            for branch in inventory
        )

        if total < quantity:
            shortages.append({
                "product_id": product_id,
                "required": quantity,
                "available": total,
                "missing": quantity - total
            })

    if shortages:
        return {
            "status": "insufficient_stock",
            "shortages": shortages
        }

    # Allocate required quantities across multiple branches.
    plan = {}

    for product_id, quantity in required.items():

        remaining = quantity

        for branch in inventory:

            available = branch["stock"].get(product_id, 0)
            take = min(available, remaining)

            if take > 0:
                plan.setdefault(branch["name"], []).append({
                    "product_id": product_id,
                    "quantity": take
                })

                remaining -= take

            if remaining == 0:
                break

    return {
        "status": "multiple_branches_required",
        "plan": plan
    }
