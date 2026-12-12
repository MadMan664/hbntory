from flask import (Blueprint, flash, g, get_flashed_messages, redirect,
                   render_template, request, url_for)

from models import Stock
from routes.auth import common_required
from services.product_api import ProductAPIError, list_products
from services.stock_rules import StockError, add_stock, remove_stock

stock_bp = Blueprint("stock", __name__)


def show_page(message="", error=""):
    """Show the stock page of the logged-in user's branch."""
    # Messages saved by add/remove before they redirected here
    for category, text in get_flashed_messages(with_categories=True):
        if category == "error":
            error = text
        else:
            message = text

    try:
        products = list_products()
    except ProductAPIError:
        products = {}
        if error == "":
            error = "Product API is not available, showing product ids only"

    rows = g.db.query(Stock).filter_by(branch_id=g.user.branch_id).all()
    in_stock = []
    for row in rows:
        if row.quantity > 0:
            name = products.get(row.product_id, "Product " + str(row.product_id))
            in_stock.append({"id": row.product_id, "name": name,
                             "quantity": row.quantity})

    return render_template("employee.html", branch=g.user.branch.name,
                           stock=in_stock, products=products,
                           message=message, error=error)


@stock_bp.route("/stock")
@common_required
def list_stock():
    return show_page()


@stock_bp.route("/stock/check")
@common_required
def check():
    product_id = request.args.get("product_id", "").strip()
    if not product_id.isdigit():
        return show_page(error="Choose a product")

    row = g.db.query(Stock).filter_by(branch_id=g.user.branch_id,
                                      product_id=int(product_id)).first()
    quantity = row.quantity if row else 0
    return show_page("Product " + product_id + ": " + str(quantity) + " available")


@stock_bp.route("/stock/add", methods=["POST"])
@common_required
def add():
    try:
        new_quantity = add_stock(g.db, g.user, request.form.get("product_id"),
                                 request.form.get("quantity"))
        flash("Stock added. New quantity: " + str(new_quantity), "message")
    except StockError as error:
        flash(str(error), "error")
    # Redirect so refreshing the page does not repeat the change
    return redirect(url_for("stock.list_stock"))


@stock_bp.route("/stock/remove", methods=["POST"])
@common_required
def remove():
    try:
        new_quantity = remove_stock(g.db, g.user, request.form.get("product_id"),
                                    request.form.get("quantity"))
        flash("Stock removed. New quantity: " + str(new_quantity), "message")
    except StockError as error:
        flash(str(error), "error")
    # Redirect so refreshing the page does not repeat the change
    return redirect(url_for("stock.list_stock"))
