from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import secrets

app = Flask(__name__)

app.secret_key = "super-secret-key-change-this"

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=False,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
)

MAX_ATTEMPTS = 5


def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ======================
# INIT DB
# ======================
def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        farmer_id TEXT,
        failed_attempts INTEGER DEFAULT 0,
        is_locked INTEGER DEFAULT 0,
        reset_token TEXT,
        last_login TEXT
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ======================
# HELPERS
# ======================
def create_reset_token():
    return secrets.token_hex(16)


# ======================
# ROUTES
# ======================
@app.route('/')
def home():
    return redirect(url_for('dashboard') if 'user' in session else url_for('login'))

@app.route('/hardware')
def hardware_panel():
    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('mech.html', user=session['user'])
# ======================
# REGISTER
# ======================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].lower()
        password = request.form['password']
        confirm = request.form['confirm']
        farmer_id = request.form['farmer_id']

        if password != confirm:
            flash("Passwords do not match!", "error")
            return redirect(url_for('register'))

        try:
            conn = get_db()
            c = conn.cursor()

            c.execute("""
                INSERT INTO users (username, password, farmer_id)
                VALUES (?, ?, ?)
            """, (username, generate_password_hash(password), farmer_id))

            conn.commit()
            conn.close()

            flash("Registration successful!", "success")
            return redirect(url_for('login'))

        except Exception as e:
            print(e)
            flash("User already exists!", "error")
            return redirect(url_for('register'))

    return render_template('register.html')


# ======================
# LOGIN
# ======================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].lower()
        password = request.form['password']

        try:
            conn = get_db()
            c = conn.cursor()

            c.execute("""
                SELECT password, failed_attempts, is_locked
                FROM users WHERE username=?
            """, (username,))
            user = c.fetchone()

            if not user:
                return "Invalid credentials"

            if user["is_locked"] == 1:
                return "Account locked. Contact admin."

            if check_password_hash(user["password"], password):
                c.execute("""
                    UPDATE users
                    SET failed_attempts=0, last_login=?
                    WHERE username=?
                """, (datetime.now().isoformat(), username))

                conn.commit()
                conn.close()

                session['user'] = username
                session.permanent = True

                return redirect(url_for('dashboard'))

            # FAIL
            attempts = user["failed_attempts"] + 1

            if attempts >= MAX_ATTEMPTS:
                c.execute("""
                    UPDATE users
                    SET failed_attempts=?, is_locked=1
                    WHERE username=?
                """, (attempts, username))

                conn.commit()
                conn.close()
                return "Account locked!"

            c.execute("""
                UPDATE users
                SET failed_attempts=?
                WHERE username=?
            """, (attempts, username))

            conn.commit()
            conn.close()

            return f"Invalid credentials ({attempts}/{MAX_ATTEMPTS})"

        except Exception as e:
            print(e)
            return "Database error"

    return render_template('login.html')


# ======================
# DASHBOARD
# ======================
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('sdg-dark.html', user=session['user'])
# Add this import at the top of app.py
import joblib
import pandas as pd

# Load trained ML model once when Flask starts
MODEL_PATH = "best_irrigation_model.pkl"
irrigation_model = joblib.load(MODEL_PATH)
print("✅ Irrigation ML model loaded successfully.")


# ==========================================
# SMART SENSOR API USING TRAINED PKL MODEL
# ==========================================
@app.route("/api/sensor", methods=["POST"])
def sensor():
    try:
        data = request.get_json()

        print("Sensor Data Received:", data)

        # IMPORTANT:
        # Your trained model expects columns:
        # temp, humidity, rain,
        # soil_moisture_valley, soil_moisture_ridge,
        # moisture_diff, avg_soil_moisture

        input_data = {
            "temp": data.get("temperature", 0),   # map temperature -> temp
            "humidity": data.get("humidity", 0),
            "rain": data.get("rainfall", 0),      # map rainfall -> rain
            "soil_moisture_valley": data.get("soil_moisture_valley", 0),
            "soil_moisture_ridge": data.get("soil_moisture_ridge", 0),
        }

        # Feature engineering (must match training code exactly)
        input_data["moisture_diff"] = (
            input_data["soil_moisture_valley"]
            - input_data["soil_moisture_ridge"]
        )

        input_data["avg_soil_moisture"] = (
            input_data["soil_moisture_valley"]
            + input_data["soil_moisture_ridge"]
        ) / 2

        # Convert to DataFrame
        df = pd.DataFrame([input_data])

        print("Model Input:")
        print(df)

        # Predict
        prediction = irrigation_model.predict(df)[0]

        # Probability (if supported)
        probability = None
        if hasattr(irrigation_model, "predict_proba"):
            probability = float(
                irrigation_model.predict_proba(df)[0][1]
            )

        # Human-readable output
        if prediction == 1:
            message = "💧 Water needed → Irrigation ON"
        else:
            message = "✅ No water needed → Irrigation OFF"

        return jsonify({
            "status": "success",
            "prediction": int(prediction),
            "probability": probability,
            "message": message,
            "input": input_data
        })

    except Exception as e:
        print("Prediction Error:", e)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# ======================
# LOGOUT
# ======================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ======================
# FORGOT PASSWORD
# ======================
@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        username = request.form['username']
        token = create_reset_token()

        conn = get_db()
        c = conn.cursor()

        c.execute("""
            UPDATE users SET reset_token=? WHERE username=?
        """, (token, username))

        conn.commit()
        conn.close()

        return f"Reset link: /reset/{token}"

    return render_template('forgot.html')


# ======================
# RESET PASSWORD
# ======================
@app.route('/reset/<token>', methods=['GET', 'POST'])
def reset(token):
    if request.method == 'POST':
        new_password = request.form['password']

        conn = get_db()
        c = conn.cursor()

        c.execute("""
            UPDATE users
            SET password=?, reset_token=NULL
            WHERE reset_token=?
        """, (generate_password_hash(new_password), token))

        conn.commit()
        conn.close()

        return redirect(url_for('login'))

    return '''
    <form method="POST">
        <input type="password" name="password" placeholder="New Password" required>
        <button type="submit">Reset</button>
    </form>
    '''


# ======================
# RUN
# ======================
if __name__ == "__main__":
    app.run(debug=True)