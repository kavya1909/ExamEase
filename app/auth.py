from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from . import mongo, login_manager
from .models import User, get_user_by_username, add_user, get_user_by_id

auth_bp = Blueprint("auth", __name__, template_folder="templates")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        school_name = request.form.get("school_name", "").strip()

        if not username or not password or not school_name:
            flash("Please provide username, password, and school name.")
            return redirect(url_for("auth.register"))

        if get_user_by_username(username):
            flash("User already exists.")
            return redirect(url_for("auth.register"))

        u = User(username)
        u.set_password(password)
        u.school_name = school_name  # ✅ add school
        add_user(u.username, u.password_hash, u.school_name)

        flash("Registered successfully! Please log in.")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user_doc = get_user_by_username(username)

        if not user_doc:
            flash("Invalid credentials")
            return redirect(url_for("auth.login"))

        u = User(
            username=user_doc["username"],
            password_hash=user_doc["password_hash"],
            school_name=user_doc.get("school_name"),
            _id=user_doc["_id"]
        )
        if not u.check_password(password):
            flash("Invalid credentials")
            return redirect(url_for("auth.login"))

        login_user(u)
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

@login_manager.user_loader
def load_user(user_id):
    doc = get_user_by_id(user_id)
    if not doc:
        return None
    return User(
        username=doc["username"],
        password_hash=doc["password_hash"],
        school_name=doc.get("school_name"),
        _id=doc["_id"]
    )
