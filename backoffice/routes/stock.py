from flask import Blueprint 
from routes.auth import common_required

stock_bp = Blueprint("stock", __name__)

@stock_bp.route("/stock")
@common_required
def list_stock():
    return "قائمة المخزون"
