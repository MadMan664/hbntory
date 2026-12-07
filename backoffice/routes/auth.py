"""Login and role checks for the Backoffice."""
from functools import wraps

from flask import (Blueprint, abort, g, redirect, render_template, request,
                   session, url_for)

from models import User
from services.security import check_password

auth_bp = Blueprint("auth", __name__)


def load_user(db):
    """Return the logged-in user, or None (deleted users count as None)."""
    user_id = session.get("user_id")
    if user_id is None:
        return None
    user = db.get(User, user_id)
    if user is None or user.is_deleted:
        session.clear()
        return None
    return user


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Show the form (GET) or check the username and password (POST)."""
    if request.method == "GET":
        return render_template("login.html")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = g.db.query(User).filter_by(username=username).first()
    if (user is None or user.is_deleted
            or not check_password(password, user.password_hash)):
        return render_template("login.html",
                               error="Invalid username or password"), 401
    session.clear()
    session["user_id"] = user.id
    return redirect(url_for("home"))


@auth_bp.route("/logout")
def logout():
    """End the session and go back to the login page."""
    session.clear()
    return redirect(url_for("auth.login"))


def role_required(role):
    """Allow the route only to logged-in users with this role (else 403)."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("auth.login"))
            if g.user.role != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


admin_required = role_required("admin")
common_required = role_required("common")
