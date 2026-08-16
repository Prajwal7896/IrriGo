import os
from datetime import timedelta
from dotenv import load_dotenv


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# CONFIGURE FLASK APPLICATION
# ============================================================

def configure_app(app):

    # --------------------------------------------------------
    # Secret Key
    # --------------------------------------------------------

    app.secret_key = os.getenv(
        "SECRET_KEY",
        "super-secret-key-change-this"
    )

    # --------------------------------------------------------
    # Database URL
    # --------------------------------------------------------

    database_url = os.getenv("DATABASE_URL")

    if database_url and database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg2://",
            1
        )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # --------------------------------------------------------
    # Session Security
    # --------------------------------------------------------

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
    )