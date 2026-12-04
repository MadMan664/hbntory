from flask import Blueprint 

stock_bp = Blueprint("stock", __name__)

@stock_bp.route("/stock")
def list_stock():
    return "قائمة المخزون"
