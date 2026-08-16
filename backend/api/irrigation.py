from flask import Blueprint, request, jsonify
import joblib
import pandas as pd


# ============================================================
# BLUEPRINT
# ============================================================

irrigation_routes = Blueprint(
    "irrigation",
    __name__
)


# ============================================================
# LOAD ML MODEL
# ============================================================

MODEL_PATH = "best_irrigation_model.pkl"

irrigation_model = None

try:

    irrigation_model = joblib.load(
        MODEL_PATH
    )

    print("✅ ML model loaded successfully")

except Exception as e:

    print("❌ Model load failed:", e)


# ============================================================
# SENSOR API
# ============================================================

@irrigation_routes.route(
    "/api/sensor",
    methods=["POST"]
)
def sensor():

    try:

        # ----------------------------------------------------
        # Get JSON data
        # ----------------------------------------------------

        data = request.get_json()

        if not data:

            return jsonify({
                "status": "error",
                "message": "No sensor data received"
            }), 400

        # ----------------------------------------------------
        # Check model
        # ----------------------------------------------------

        if irrigation_model is None:

            return jsonify({
                "status": "error",
                "message": "Model not loaded"
            }), 500

        print(
            "Sensor Data Received:",
            data
        )

        # ----------------------------------------------------
        # Prepare input
        # ----------------------------------------------------

        input_data = {

            "temp": data.get(
                "temperature",
                0
            ),

            "humidity": data.get(
                "humidity",
                0
            ),

            "rain": data.get(
                "rainfall",
                0
            ),

            "soil_moisture_valley": data.get(
                "soil_moisture_valley",
                0
            ),

            "soil_moisture_ridge": data.get(
                "soil_moisture_ridge",
                0
            )
        }

        # ----------------------------------------------------
        # Feature engineering
        # ----------------------------------------------------

        input_data["moisture_diff"] = (

            input_data["soil_moisture_valley"]
            -
            input_data["soil_moisture_ridge"]

        )

        input_data["avg_soil_moisture"] = (

            input_data["soil_moisture_valley"]
            +
            input_data["soil_moisture_ridge"]

        ) / 2

        # ----------------------------------------------------
        # Create DataFrame
        # ----------------------------------------------------

        df = pd.DataFrame(
            [input_data]
        )

        print("Model Input:")
        print(df)

        # ----------------------------------------------------
        # Prediction
        # ----------------------------------------------------

        prediction = irrigation_model.predict(
            df
        )[0]

        # ----------------------------------------------------
        # Prediction probability
        # ----------------------------------------------------

        probability = None

        if hasattr(
            irrigation_model,
            "predict_proba"
        ):

            probability = float(
                irrigation_model
                .predict_proba(df)[0][1]
            )

        # ----------------------------------------------------
        # Generate message
        # ----------------------------------------------------

        if prediction == 1:

            message = (
                "💧 Water needed → "
                "Irrigation ON"
            )

        else:

            message = (
                "✅ No water needed → "
                "Irrigation OFF"
            )

        # ----------------------------------------------------
        # Response
        # ----------------------------------------------------

        return jsonify({

            "status": "success",

            "prediction": int(
                prediction
            ),

            "probability": probability,

            "message": message,

            "input": input_data
        })

    except Exception as e:

        print(
            "Prediction Error:",
            e
        )

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500