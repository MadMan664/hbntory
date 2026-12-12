from flask import Flask     
from routes.stock import stock_bp
from flask import g, redirect, request, url_for

from config import SECRET_KEY
from db import SessionLocal
from routes.auth import auth_bp, load_user
from routes.admin import admin_bp

app = Flask(__name__)
app.register_blueprint(stock_bp)
app.config["SECRET_KEY"] = SECRET_KEY
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)


@app.before_request
def load_logged_in_user():
    """Open a database session, load the user and require login."""
    g.db = SessionLocal()
    g.user = load_user(g.db)
    if g.user is None and request.endpoint not in ("auth.login", "static"):
        return redirect(url_for("auth.login"))


@app.teardown_request
def close_db(error):
    """Close the database session after every request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/")
def home():
    if g.user.role == "admin":
        return redirect(url_for("admin.list_users"))
    return redirect(url_for("stock.list_stock"))


if __name__ =="__main__":
    app.run(debug=True)

