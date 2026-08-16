from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from datetime import datetime
import secrets

from models import db, User


# ============================================================
# BLUEPRINT
# ============================================================

auth_routes = Blueprint(
    "auth",
    __name__
)


# ============================================================
# CONSTANTS
# ============================================================

MAX_ATTEMPTS = 5


# ============================================================
# CREATE RESET TOKEN
# ============================================================

def create_reset_token():
    return secrets.token_hex(16)


# ============================================================
# REGISTER
# ============================================================

@auth_routes.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        username = request.form["username"].lower()
        password = request.form["password"]
        confirm = request.form["confirm"]
        farmer_id = request.form["farmer_id"]

        # ----------------------------------------------------
        # Password confirmation
        # ----------------------------------------------------

        if password != confirm:

            flash(
                "Passwords do not match!",
                "error"
            )

            return redirect(
                url_for("auth.register")
            )

        # ----------------------------------------------------
        # Check existing user
        # ----------------------------------------------------

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:

            flash(
                "Username already exists!",
                "error"
            )

            return redirect(
                url_for("auth.register")
            )

        # ----------------------------------------------------
        # Create user
        # ----------------------------------------------------

        try:

            user = User(
                username=username,
                password=generate_password_hash(password),
                farmer_id=farmer_id
            )

            db.session.add(user)
            db.session.commit()

            flash(
                "Registration successful!",
                "success"
            )

            return redirect(
                url_for("auth.login")
            )

        except Exception as e:

            db.session.rollback()

            print("Registration error:", e)

            flash(
                "Registration failed!",
                "error"
            )

            return redirect(
                url_for("auth.register")
            )

    return render_template("register.html")


# ============================================================
# LOGIN
# ============================================================

@auth_routes.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        username = request.form["username"].lower()
        password = request.form["password"]

        try:

            user = User.query.filter_by(
                username=username
            ).first()

            # ------------------------------------------------
            # User not found
            # ------------------------------------------------

            if not user:

                return "Invalid credentials"

            # ------------------------------------------------
            # Account locked
            # ------------------------------------------------

            if user.is_locked:

                return "Account locked. Contact admin."

            # ------------------------------------------------
            # Correct password
            # ------------------------------------------------

            if check_password_hash(
                user.password,
                password
            ):

                user.failed_attempts = 0

                user.last_login = (
                    datetime.now().isoformat()
                )

                db.session.commit()

                session["user"] = username
                session.permanent = True

                return redirect(
                    url_for("dashboard")
                )

            # ------------------------------------------------
            # Wrong password
            # ------------------------------------------------

            user.failed_attempts += 1

            if user.failed_attempts >= MAX_ATTEMPTS:

                user.is_locked = True

            db.session.commit()

            return (
                f"Invalid credentials "
                f"({user.failed_attempts}/{MAX_ATTEMPTS})"
            )

        except Exception as e:

            db.session.rollback()

            print("Login error:", e)

            return "Database error"

    return render_template("login.html")


# ============================================================
# FORGOT PASSWORD
# ============================================================

@auth_routes.route(
    "/forgot",
    methods=["GET", "POST"]
)
def forgot():

    if request.method == "POST":

        username = request.form["username"]

        token = create_reset_token()

        user = User.query.filter_by(
            username=username
        ).first()

        if user:

            user.reset_token = token

            db.session.commit()

            return (
                f"Reset link: "
                f"/reset/{token}"
            )

        return "If the username exists, a reset link has been generated."

    return render_template("forgot.html")


# ============================================================
# RESET PASSWORD
# ============================================================

@auth_routes.route(
    "/reset/<token>",
    methods=["GET", "POST"]
)
def reset(token):

    if request.method == "POST":

        new_password = request.form["password"]

        user = User.query.filter_by(
            reset_token=token
        ).first()

        if user:

            user.password = generate_password_hash(
                new_password
            )

            user.reset_token = None

            user.failed_attempts = 0
            user.is_locked = False

            db.session.commit()

        return redirect(
            url_for("auth.login")
        )

    return """
    <form method="POST">
        <input
            type="password"
            name="password"
            placeholder="New password"
            required
        >
        <button type="submit">
            Reset Password
        </button>
    </form>
    """