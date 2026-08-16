from pathlib import Path

import joblib
import pandas as pd


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent


# ============================================================
# FILE PATHS
# ============================================================

MODEL_PATH = PROJECT_ROOT / "best_irrigation_model.pkl"

FEATURE_IMPORTANCE_PATH = (
    PROJECT_ROOT / "feature_importance.csv"
)


# ============================================================
# SAVE BEST MODEL
# ============================================================

def save_best_model(
    best_model,
    best_model_name,
    best_f1,
    results_df,
    X_test
):

    # ========================================================
    # SAVE MODEL
    # ========================================================

    joblib.dump(
        best_model,
        MODEL_PATH
    )

    print(
        f"\n✅ Best model saved to:"
        f"\n{MODEL_PATH}"
    )

    # ========================================================
    # FEATURE IMPORTANCE
    # ========================================================

    model = best_model.named_steps["model"]

    if hasattr(
        model,
        "feature_importances_"
    ):

        importances = model.feature_importances_

        # Get feature names from original dataset
        preprocessor = (
            best_model
            .named_steps["preprocessor"]
        )

        feature_names = (
            preprocessor
            .get_feature_names_out()
        )

        feature_importance_df = pd.DataFrame({

            "Feature": feature_names,

            "Importance": importances

        })

        feature_importance_df = (
            feature_importance_df
            .sort_values(
                "Importance",
                ascending=False
            )
            .reset_index(drop=True)
        )

        feature_importance_df.to_csv(

            FEATURE_IMPORTANCE_PATH,

            index=False
        )

        print(
            "\n✅ Feature importance saved to:"
            f"\n{FEATURE_IMPORTANCE_PATH}"
        )

        print(
            "\nTop Feature Importances:"
        )

        print(
            feature_importance_df.head(20)
        )

    else:

        print(
            "\nℹ️ Best model does not provide "
            "feature_importances_."
        )

    # ========================================================
    # SAMPLE PREDICTION
    # ========================================================

    if len(X_test) > 0:

        sample = X_test.iloc[[0]]

        prediction = best_model.predict(
            sample
        )[0]

        print(
            "\n" + "=" * 70
        )

        print(
            "SAMPLE PREDICTION"
        )

        print(
            "=" * 70
        )

        print(
            "\nSample:"
        )

        print(
            sample
        )

        print(
            f"\nPredicted water_needed: "
            f"{prediction}"
        )

    # ========================================================
    # FINAL INFORMATION
    # ========================================================

    print(
        "\n" + "=" * 70
    )

    print(
        "MODEL SAVING COMPLETED"
    )

    print(
        "=" * 70
    )

    print(
        f"\nBest Model : {best_model_name}"
    )

    print(
        f"Best F1    : {best_f1:.4f}"
    )

    print(
        "\nTraining completed successfully."
    )