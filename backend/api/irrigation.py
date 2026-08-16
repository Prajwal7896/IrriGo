from flask import Blueprint, request, jsonify
import joblib
import pandas as pd
from pathlib import Path


# ============================================================
# BLUEPRINT
# ============================================================

irrigation_routes = Blueprint(
    "irrigation",
    __name__
)


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR.parent
    / "model"
    / "best_irrigation_model.pkl"
)


# ============================================================
# LOAD ML MODEL
# ============================================================

irrigation_model = None

print("=" * 60)
print("IRRIGATION ML MODEL")
print("=" * 60)

print(f"API directory : {BASE_DIR}")
print(f"Model path    : {MODEL_PATH}")
print(f"Model exists  : {MODEL_PATH.exists()}")

try:

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found:\n{MODEL_PATH}"
        )

    irrigation_model = joblib.load(
        MODEL_PATH
    )

    print("✅ ML model loaded successfully")
    print(
        f"Model type   : "
        f"{type(irrigation_model).__name__}"
    )

except Exception as e:

    print("❌ Model load failed:")
    print(e)

print("=" * 60)


# ============================================================
# SENSOR API
# ============================================================

@irrigation_routes.route(
    "/api/sensor",
    methods=["POST"]
)
def sensor():

    try:

        # ====================================================
        # GET JSON DATA
        # ====================================================

        data = request.get_json(silent=True)

        if not data:

            return jsonify({
                "status": "error",
                "message": "No sensor data received"
            }), 400


        # ====================================================
        # CHECK MODEL
        # ====================================================

        if irrigation_model is None:

            return jsonify({
                "status": "error",
                "message": "ML model is not loaded"
            }), 500


        print("\n" + "=" * 60)
        print("SENSOR DATA RECEIVED")
        print("=" * 60)

        print(data)


        # ====================================================
        # REQUIRED SENSOR VALUES
        # ====================================================

        required_fields = [
            "soil_moisture_ridge",
            "soil_moisture_valley",
            "temperature",
            "humidity",
            "rainfall"
        ]


        missing_fields = [
            field
            for field in required_fields
            if field not in data
        ]


        if missing_fields:

            return jsonify({

                "status": "error",

                "message":
                    "Missing sensor values",

                "missing_fields":
                    missing_fields

            }), 400


        # ====================================================
        # CONVERT SENSOR VALUES
        # ====================================================

        try:

            soil_moisture_ridge = float(
                data["soil_moisture_ridge"]
            )

            soil_moisture_valley = float(
                data["soil_moisture_valley"]
            )

            temperature = float(
                data["temperature"]
            )

            humidity = float(
                data["humidity"]
            )

            rainfall = float(
                data["rainfall"]
            )

        except (ValueError, TypeError):

            return jsonify({

                "status": "error",

                "message":
                    "Sensor values must be numeric"

            }), 400


        # ====================================================
        # BASIC SENSOR VALIDATION
        # ====================================================

        if not 0 <= soil_moisture_ridge <= 100:

            return jsonify({

                "status": "error",

                "message":
                    "soil_moisture_ridge must be between 0 and 100"

            }), 400


        if not 0 <= soil_moisture_valley <= 100:

            return jsonify({

                "status": "error",

                "message":
                    "soil_moisture_valley must be between 0 and 100"

            }), 400


        if not 0 <= humidity <= 100:

            return jsonify({

                "status": "error",

                "message":
                    "humidity must be between 0 and 100"

            }), 400


        if temperature < -50 or temperature > 70:

            return jsonify({

                "status": "error",

                "message":
                    "Invalid temperature value"

            }), 400


        if rainfall < 0:

            return jsonify({

                "status": "error",

                "message":
                    "rainfall cannot be negative"

            }), 400


        # ====================================================
        # FEATURE ENGINEERING
        # ====================================================

        moisture_diff = (
            soil_moisture_valley
            -
            soil_moisture_ridge
        )


        avg_soil_moisture = (
            soil_moisture_valley
            +
            soil_moisture_ridge
        ) / 2


        # ====================================================
        # CREATE MODEL INPUT
        # ====================================================

        input_data = {

            "soil_moisture_ridge":
                soil_moisture_ridge,

            "soil_moisture_valley":
                soil_moisture_valley,

            "temp":
                temperature,

            "humidity":
                humidity,

            "rain":
                rainfall,

            "moisture_diff":
                moisture_diff,

            "avg_soil_moisture":
                avg_soil_moisture
        }


        df = pd.DataFrame(
            [input_data]
        )


        print("\nMODEL INPUT")
        print(df)


        # ====================================================
        # PREDICTION
        # ====================================================

        prediction = irrigation_model.predict(
            df
        )[0]


        prediction = int(
            prediction
        )


        # ====================================================
        # PREDICTION PROBABILITY
        # ====================================================

        probability = None

        if hasattr(
            irrigation_model,
            "predict_proba"
        ):

            probabilities = (
                irrigation_model
                .predict_proba(df)
            )


            # -----------------------------------------------
            # Safely find probability for class 1
            # -----------------------------------------------

            if hasattr(
                irrigation_model,
                "classes_"
            ):

                classes = list(
                    irrigation_model.classes_
                )

            else:

                classes = [0, 1]


            if 1 in classes:

                water_index = classes.index(1)

                probability = float(
                    probabilities[
                        0
                    ][
                        water_index
                    ]
                )


        # ====================================================
        # IRRIGATION DECISION
        # ====================================================

        if prediction == 1:

            irrigation_status = "ON"

            message = (
                "💧 Water needed → "
                "Irrigation ON"
            )

        else:

            irrigation_status = "OFF"

            message = (
                "✅ No water needed → "
                "Irrigation OFF"
            )


        # ====================================================
        # RESPONSE
        # ====================================================

        response = {

            "status":
                "success",

            "prediction":
                prediction,

            "irrigation":
                irrigation_status,

            "probability":
                probability,

            "message":
                message,

            "sensor_data": {

                "soil_moisture_ridge":
                    soil_moisture_ridge,

                "soil_moisture_valley":
                    soil_moisture_valley,

                "temperature":
                    temperature,

                "humidity":
                    humidity,

                "rainfall":
                    rainfall
            },

            "features": {

                "moisture_diff":
                    moisture_diff,

                "avg_soil_moisture":
                    avg_soil_moisture
            }
        }


        # ====================================================
        # PRINT RESULT
        # ====================================================

        print("\n" + "=" * 60)
        print("PREDICTION RESULT")
        print("=" * 60)

        print(
            f"Prediction    : {prediction}"
        )

        print(
            f"Irrigation    : {irrigation_status}"
        )

        print(
            f"Probability   : {probability}"
        )

        print(
            f"Message       : {message}"
        )

        print("=" * 60)


        return jsonify(
            response
        )


    # ========================================================
    # ERROR HANDLING
    # ========================================================

    except Exception as e:

        print("\n❌ Prediction Error:")
        print(e)

        return jsonify({

            "status":
                "error",

            "message":
                str(e)

        }), 500