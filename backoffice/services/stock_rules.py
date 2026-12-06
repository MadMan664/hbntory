"""Stock validation rules. Every stock change goes through these functions.

The branch always comes from the logged-in user, never from the request.
"""
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from models import Branch, Stock
from services.product_api import ProductAPIError, product_exists


class StockError(Exception):
    """A stock operation was refused. The message says why."""


def positive_int(value, name):
    """Accept 3 or "3"; refuse 0, -1, 2.5, "abc" and True."""
    if isinstance(value, str) and value.strip().isdecimal():
        value = int(value)
    if type(value) is not int or value <= 0:
        raise StockError("{} must be a positive whole number".format(name))
    return value


def check_stock_user(db, user):
    """Only a common user with an existing branch may change stock."""
    if user.role != "common":
        raise StockError("Only common users can manage stock")
    if db.get(Branch, user.branch_id) is None:
        raise StockError("Your branch does not exist")


def find_row(db, user, product_id):
    """Return the stock row of this product in the user's branch, or None."""
    return db.query(Stock).filter_by(branch_id=user.branch_id,
                                     product_id=product_id).first()


def add_stock(db, user, product_id, quantity):
    """Add units to the user's branch. Returns the new quantity."""
    check_stock_user(db, user)
    product_id = positive_int(product_id, "Product id")
    quantity = positive_int(quantity, "Quantity")
    try:
        if not product_exists(product_id):
            raise StockError(
                "Product {} does not exist in the Product API".format(
                    product_id))
    except ProductAPIError as error:
        raise StockError(str(error))
    if find_row(db, user, product_id) is None:
        db.add(Stock(branch_id=user.branch_id, product_id=product_id,
                     quantity=quantity))
    else:
        db.execute(update(Stock)
                   .where(Stock.branch_id == user.branch_id,
                          Stock.product_id == product_id)
                   .values(quantity=Stock.quantity + quantity))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise StockError("Stock changed at the same time, please try again")
    return find_row(db, user, product_id).quantity


def remove_stock(db, user, product_id, quantity):
    """Remove units from the user's branch. Returns the new quantity."""
    check_stock_user(db, user)
    product_id = positive_int(product_id, "Product id")
    quantity = positive_int(quantity, "Quantity")
    # Check and subtract in one statement, so stock never goes negative.
    result = db.execute(update(Stock)
                        .where(Stock.branch_id == user.branch_id,
                               Stock.product_id == product_id,
                               Stock.quantity >= quantity)
                        .values(quantity=Stock.quantity - quantity))
    if result.rowcount == 0:
        db.rollback()
        row = find_row(db, user, product_id)
        available = row.quantity if row else 0
        raise StockError(
            "Not enough stock: only {} available".format(available))
    db.commit()
    return find_row(db, user, product_id).quantity
