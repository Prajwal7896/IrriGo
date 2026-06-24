from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from flask_sqlalchemy import SQLAlchemy
import secrets
from dotenv import load_dotenv



app = Flask(__name__)
app.secret_key = "super-secret-key-change-this"

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
)

MAX_ATTEMPTS = 5


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    farmer_id = db.Column(db.String(120), nullable=False)
    failed_attempts = db.Column(db.Integer, default=0)
    is_locked = db.Column(db.Boolean, default=False)
    reset_token = db.Column(db.String(120))
    last_login = db.Column(db.String(120))

with app.app_context():
    try:
        db.create_all()
        print("DB initialized")
    except Exception as e:
        print("DB init failed:", e)

def create_reset_token():
    return secrets.token_hex(16)


@app.route('/')
def home():
    return redirect(url_for('dashboard') if 'user' in session else url_for('login'))

@app.route('/hardware')
def hardware_panel():
    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('mech.html', user=session['user'])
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
            user = User(
                username=username,
                password=generate_password_hash(password),
                farmer_id=farmer_id
            )

            db.session.add(user)
            db.session.commit()

            flash("Registration successful!", "success")
            return redirect(url_for('login'))

        except Exception as e:
            print(e)
            flash("User already exists!", "error")
            return redirect(url_for('register'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].lower()
        password = request.form['password']

        try:
            user = User.query.filter_by(username=username).first()

            if not user:
                return "Invalid credentials"

            if user.is_locked:
                return "Account locked. Contact admin."

            if check_password_hash(user.password, password):
                user.failed_attempts = 0
                user.last_login = datetime.now().isoformat()

                db.session.commit()

                session['user'] = username
                session.permanent = True

                return redirect(url_for('dashboard'))

            user.failed_attempts += 1

            if user.failed_attempts >= MAX_ATTEMPTS:
                user.is_locked = True

            db.session.commit()

            return f"Invalid credentials ({user.failed_attempts}/{MAX_ATTEMPTS})"

        except Exception as e:
            print(e)
            return "Database error"

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('sdg-dark.html', user=session['user'])
import joblib
import pandas as pd

MODEL_PATH = "best_irrigation_model.pkl"
irrigation_model = None

try:
    irrigation_model = joblib.load(MODEL_PATH)
    print("✅ ML model loaded")
except Exception as e:
    print("❌ Model load failed:", e)


@app.route("/api/sensor", methods=["POST"])
def sensor():
    try:
        data = request.get_json()
        if irrigation_model is None:
            return jsonify({
                "status": "error",
                "message": "Model not loaded"
            }), 500
        
        print("Sensor Data Received:", data)


        input_data = {
            "temp": data.get("temperature", 0),
            "humidity": data.get("humidity", 0),
            "rain": data.get("rainfall", 0),
            "soil_moisture_valley": data.get("soil_moisture_valley", 0),
            "soil_moisture_ridge": data.get("soil_moisture_ridge", 0),
        }

        input_data["moisture_diff"] = (
            input_data["soil_moisture_valley"]
            - input_data["soil_moisture_ridge"]
        )

        input_data["avg_soil_moisture"] = (
            input_data["soil_moisture_valley"]
            + input_data["soil_moisture_ridge"]
        ) / 2

        df = pd.DataFrame([input_data])

        print("Model Input:")
        print(df)

        prediction = irrigation_model.predict(df)[0]

        probability = None
        if hasattr(irrigation_model, "predict_proba"):
            probability = float(
                irrigation_model.predict_proba(df)[0][1]
            )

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

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        username = request.form['username']
        token = create_reset_token()

        user = User.query.filter_by(username=username).first()

        if user:
            user.reset_token = token
            db.session.commit()

        return f"Reset link: /reset/{token}"

    return render_template('forgot.html')


@app.route('/reset/<token>', methods=['GET', 'POST'])
def reset(token):
    if request.method == 'POST':
        new_password = request.form['password']

        user = User.query.filter_by(reset_token=token).first()

        if user:
            user.password = generate_password_hash(new_password)
            user.reset_token = None

            db.session.commit()

        return redirect(url_for('login'))

    return '''
    <form method="POST">
        <input type="password" name="password" required>
        <button type="submit">Reset</button>
    </form>
    '''


if __name__ == "__main__":
    app.run(debug=True)
