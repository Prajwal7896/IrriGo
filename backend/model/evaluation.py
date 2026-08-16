from pathlib import Path

import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent

METRICS_DIR = PROJECT_ROOT / "metrics"

METRICS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# EVALUATE ALL MODELS
# ============================================================

def evaluate_models(
    trained_models,
    X_test,
    y_test,
    X
):

    results = []

    best_model = None
    best_model_name = ""
    best_f1 = -1

    # ========================================================
    # EVALUATE EACH MODEL
    # ========================================================

    for model_name, pipeline in trained_models.items():

        print("\n" + "=" * 70)
        print(f"Evaluating {model_name}")
        print("=" * 70)

        # ----------------------------------------------------
        # Prediction
        # ----------------------------------------------------

        y_pred = pipeline.predict(X_test)

        # ====================================================
        # GENERAL METRICS
        # ====================================================

        accuracy = accuracy_score(
            y_test,
            y_pred
        )

        weighted_precision = precision_score(
            y_test,
            y_pred,
            average="weighted",
            zero_division=0
        )

        weighted_recall = recall_score(
            y_test,
            y_pred,
            average="weighted",
            zero_division=0
        )

        weighted_f1 = f1_score(
            y_test,
            y_pred,
            average="weighted",
            zero_division=0
        )

        # ====================================================
        # WATER NEEDED = 1 METRICS
        # ====================================================

        water_precision = precision_score(
            y_test,
            y_pred,
            pos_label=1,
            zero_division=0
        )

        water_recall = recall_score(
            y_test,
            y_pred,
            pos_label=1,
            zero_division=0
        )

        water_f1 = f1_score(
            y_test,
            y_pred,
            pos_label=1,
            zero_division=0
        )

        # ====================================================
        # PRINT METRICS
        # ====================================================

        print(f"Accuracy              : {accuracy:.4f}")

        print(
            f"Weighted Precision    : "
            f"{weighted_precision:.4f}"
        )

        print(
            f"Weighted Recall       : "
            f"{weighted_recall:.4f}"
        )

        print(
            f"Weighted F1           : "
            f"{weighted_f1:.4f}"
        )

        print(
            f"Water Precision       : "
            f"{water_precision:.4f}"
        )

        print(
            f"Water Recall          : "
            f"{water_recall:.4f}"
        )

        print(
            f"Water F1              : "
            f"{water_f1:.4f}"
        )

        # ====================================================
        # CLASSIFICATION REPORT
        # ====================================================

        report = classification_report(
            y_test,
            y_pred,
            zero_division=0
        )

        print("\nClassification Report:")
        print(report)

        # ====================================================
        # CONFUSION MATRIX
        # ====================================================

        matrix = confusion_matrix(
            y_test,
            y_pred
        )

        print("\nConfusion Matrix:")
        print(matrix)

        # ====================================================
        # SAVE METRICS
        # ====================================================

        metrics_df = pd.DataFrame({

            "Metric": [
                "Accuracy",
                "Weighted Precision",
                "Weighted Recall",
                "Weighted F1",
                "Water Precision",
                "Water Recall",
                "Water F1"
            ],

            "Value": [
                accuracy,
                weighted_precision,
                weighted_recall,
                weighted_f1,
                water_precision,
                water_recall,
                water_f1
            ]

        })

        metrics_df.to_csv(
            METRICS_DIR /
            f"{model_name}_metrics.csv",
            index=False
        )

        # ====================================================
        # SAVE CLASSIFICATION REPORT
        # ====================================================

        report_path = (
            METRICS_DIR /
            f"{model_name}_classification_report.txt"
        )

        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(report)

        # ====================================================
        # SAVE CONFUSION MATRIX
        # ====================================================

        matrix_path = (
            METRICS_DIR /
            f"{model_name}_confusion_matrix.csv"
        )

        pd.DataFrame(
            matrix,
            index=[
                "Actual_0",
                "Actual_1"
            ],
            columns=[
                "Predicted_0",
                "Predicted_1"
            ]
        ).to_csv(
            matrix_path
        )

        # ====================================================
        # STORE RESULTS
        # ====================================================

        results.append({

            "Model": model_name,

            "Accuracy": accuracy,

            "Weighted Precision":
                weighted_precision,

            "Weighted Recall":
                weighted_recall,

            "Weighted F1":
                weighted_f1,

            "Water Precision":
                water_precision,

            "Water Recall":
                water_recall,

            "Water F1":
                water_f1

        })

        # ====================================================
        # SELECT BEST MODEL
        # ====================================================
        #
        # For irrigation, we use Water F1 instead of
        # weighted F1 because class 1 is the important class.
        #
        # ====================================================

        if water_f1 > best_f1:

            best_f1 = water_f1

            best_model = pipeline

            best_model_name = model_name

    # ========================================================
    # MODEL COMPARISON
    # ========================================================

    results_df = pd.DataFrame(
        results
    )

    results_df = results_df.sort_values(
        by="Water F1",
        ascending=False
    ).reset_index(
        drop=True
    )

    # ========================================================
    # DISPLAY FINAL COMPARISON
    # ========================================================

    print("\n" + "=" * 70)
    print("FINAL MODEL COMPARISON")
    print("=" * 70)

    print(results_df.to_string(index=False))

    # ========================================================
    # SAVE MODEL COMPARISON
    # ========================================================

    results_df.to_csv(
        PROJECT_ROOT /
        "model_comparison.csv",
        index=False
    )

    # ========================================================
    # BEST MODEL
    # ========================================================

    print("\n" + "=" * 70)

    print(
        f"🏆 Best Model: "
        f"{best_model_name}"
    )

    print(
        f"💧 Best Water F1: "
        f"{best_f1:.4f}"
    )

    print("=" * 70)

    return (
        results_df,
        best_model,
        best_model_name,
        best_f1
    )