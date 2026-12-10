
from pathlib import Path
import os
import sqlite3
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "foodloop.db"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "pages"),
    static_folder=str(BASE_DIR),
)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-secret-key")


def connect_database():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


@app.route("/")
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login_submit():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    db = connect_database()
    user = db.execute(
        """
        SELECT id, name, email, role, active
        FROM users
        WHERE LOWER(email) = ? AND password = ? 
        """,
        (email, password),
    ).fetchone()
    db.close()

    if not user or not user["active"]:
        return render_template(
            "login.html",
            error="Invalid email or password.",
        )

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["user_role"] = user["role"]

    if user["role"].lower() == "admin":
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("customer_dashboard"))


@app.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() == "admin":
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("customer_dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() != "admin":
        return redirect(url_for("customer_dashboard"))

    return render_template("admin/dashboard.html")


@app.route("/admin/users")
def admin_users():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() != "admin":
        return redirect(url_for("customer_dashboard"))
    return render_template("admin/users.html")


@app.route("/admin/collections")
def admin_collections():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() != "admin":
        return redirect(url_for("customer_dashboard"))
    return render_template("admin/collections.html")


@app.route("/admin/reports")
def admin_reports():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() != "admin":
        return redirect(url_for("customer_dashboard"))
    return render_template("admin/reports.html")


@app.route("/customer")
def customer_dashboard():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    if session["user_role"].lower() == "admin":
        return redirect(url_for("admin_dashboard"))
    return render_template("customers/index.html")


@app.route("/api/reports")
def reports():
    if not session.get("user_id"):
        return jsonify({"error": "Not authorised"}), 401

    db = connect_database()

    food = db.execute(
        """
        SELECT COALESCE(SUM(quantity_delivered), 0)
        FROM collections
        WHERE status = 'Completed'
        """
    ).fetchone()[0]

    completed = db.execute(
        """
        SELECT COUNT(*)
        FROM collections
        WHERE status = 'Completed'
        """
    ).fetchone()[0]

    pending = db.execute(
        """
        SELECT COUNT(*)
        FROM collections
        WHERE status IN ('Requested', 'Approved', 'Assigned')
        """
    ).fetchone()[0]

    users = db.execute(
        "SELECT COUNT(*) FROM users WHERE active = 1"
    ).fetchone()[0]

    db.close()

    return jsonify({
        "foodSaved": food,
        "completed": completed,
        "pending": pending,
        "users": users,
    })


if __name__ == "__main__":
    from database import create_database
    create_database()
    app.run(debug=True, host="localhost", port=8000)
