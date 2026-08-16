from flask_sqlalchemy import SQLAlchemy


# ============================================================
# DATABASE OBJECT
# ============================================================

db = SQLAlchemy()


# ============================================================
# USER MODEL
# ============================================================

class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    farmer_id = db.Column(
        db.String(120),
        nullable=False
    )

    failed_attempts = db.Column(
        db.Integer,
        default=0
    )

    is_locked = db.Column(
        db.Boolean,
        default=False
    )

    reset_token = db.Column(
        db.String(120)
    )

    last_login = db.Column(
        db.String(120)
    )