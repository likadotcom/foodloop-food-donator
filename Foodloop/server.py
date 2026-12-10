from pathlib import Path
import os

from flask import Flask, jsonify, redirect, render_template, request, session, url_for


BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "pages"),
    static_folder=str(BASE_DIR),
    static_url_path="",
)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "assignment-demo-only")


DEMO_USERS = [
    {
        "name": "John Smith",
        "email": "john@example.com",
        "password": "johnpassword",
        "role": "Donor",
        "active": True,
    },
    {
        "name": "Sarah Jones",
        "email": "sarah@example.com",
        "password": "sarahpassword",
        "role": "Recipient",
        "active": True,
    },
    {
        "name": "David Brown",
        "email": "david@example.com",
        "password": "davidpassword",
        "role": "Volunteer",
        "active": False,
    },
    {
        "name": "Emily Wilson",
        "email": "emily@example.com",
        "password": "emilypassword",
        "role": "Donor",
        "active": True,
    },
    {
        "name": "Lika Malova",
        "email": "lika@example.com",
        "password": "likapassword",
        "role": "Admin",
        "active": True,
    },
    {
        "name": "Susmita Roy",
        "email": "susmita@example.com",
        "password": "susmitapassword",
        "role": "Admin",
        "active": True,
    },
]


@app.route("/")
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login_submit():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = next(
        (
            item
            for item in DEMO_USERS
            if item["email"].lower() == email
            and item["password"] == password
            and item["active"]
        ),
        None,
    )

    if not user:
        return render_template(
            "login.html",
            error="Invalid email or password.",
        )

    session["user_id"] = user["email"]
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

    return jsonify({
        "foodSaved": 1250,
        "completed": 48,
        "pending": 12,
        "users": len(DEMO_USERS),
    })


if __name__ == "__main__":
    app.run(debug=True, host="localhost", port=8000)
