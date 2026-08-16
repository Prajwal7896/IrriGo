from pathlib import Path

from flask import Flask, render_template, redirect, url_for, session

from config import configure_app
from models import db
from auth import auth_routes
from irrigation import irrigation_routes


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent

TEMPLATES_DIR = PROJECT_ROOT / "templates"


# ============================================================
# CREATE FLASK APP
# ============================================================

app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR)
)


# ============================================================
# CONFIGURATION
# ============================================================

configure_app(app)


# ============================================================
# DATABASE
# ============================================================

db.init_app(app)


# ============================================================
# REGISTER BLUEPRINTS
# ============================================================

app.register_blueprint(auth_routes)
app.register_blueprint(irrigation_routes)


# ============================================================
# CREATE DATABASE TABLES
# ============================================================

with app.app_context():

    try:

        db.create_all()

        print("✅ Database initialized")

    except Exception as e:

        print("❌ Database initialization failed:", e)


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():

    if "user" in session:

        return redirect(
            url_for("dashboard")
        )

    return redirect(
        url_for("auth.login")
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "sdg-dark.html",
        user=session["user"]
    )


# ============================================================
# HARDWARE PANEL
# ============================================================

@app.route("/hardware")
def hardware_panel():

    if "user" not in session:

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "mech.html",
        user=session["user"]
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("auth.login")
    )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )