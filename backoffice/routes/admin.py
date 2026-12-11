from flask import Blueprint, abort, g, redirect, render_template, request

from models import Branch, User
from routes.auth import admin_required
from services.security import hash_password

admin_bp = Blueprint("admin", __name__)


def check_form(username, branch_id, user_id=None):
    """Return an error message, or "" if the form is valid."""
    if username == "":
        return "Username is required"
    if g.db.get(Branch, branch_id) is None:
        return "Choose a valid branch"
    other = g.db.query(User).filter_by(username=username).first()
    if other is not None and other.id != user_id:
        return "Username already exists"
    return ""


@admin_bp.route("/admin/users")
@admin_required
def list_users():
    users = g.db.query(User).filter_by(role="common").all()
    return render_template("admin_users.html", users=users)


@admin_bp.route("/admin/users/new", methods=["GET", "POST"])
@admin_required
def create_user():
    branches = g.db.query(Branch).all()
    if request.method == "GET":
        return render_template("user_form.html", user=None, branches=branches)

    username = request.form["username"].strip()
    password = request.form["password"]
    branch_id = request.form.get("branch_id", type=int)

    error = check_form(username, branch_id)
    if error == "" and password == "":
        error = "Password is required"
    if error != "":
        return render_template("user_form.html", user=None, branches=branches, error=error)

    g.db.add(User(username=username, role="common", branch_id=branch_id,
                  password_hash=hash_password(password)))
    g.db.commit()
    return redirect("/admin/users")


@admin_bp.route("/admin/users/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_user(user_id):
    user = g.db.get(User, user_id)
    if user is None or user.role != "common" or user.is_deleted:
        abort(404)

    branches = g.db.query(Branch).all()
    if request.method == "GET":
        return render_template("user_form.html", user=user, branches=branches)

    username = request.form["username"].strip()
    password = request.form["password"]
    branch_id = request.form.get("branch_id", type=int)

    error = check_form(username, branch_id, user.id)
    if error != "":
        return render_template("user_form.html", user=user, branches=branches, error=error)

    user.username = username
    user.branch_id = branch_id
    if password != "":
        user.password_hash = hash_password(password)
    g.db.commit()
    return redirect("/admin/users")


@admin_bp.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):
    user = g.db.get(User, user_id)
    if user is None or user.role != "common":
        abort(404)

    user.is_deleted = True
    g.db.commit()
    return redirect("/admin/users")
