from data_preprocessing import prepare_data
from model_training import train_models
from evaluation import evaluate_models
from model_utils import save_best_model


def main():

    print("\n" + "=" * 70)
    print("IRRIGATION ML TRAINING PIPELINE")
    print("=" * 70)

    # ========================================================
    # 1. LOAD AND PREPARE DATA
    # ========================================================

    print("\n[1/4] Preparing dataset...")

    X_train, X_test, y_train, y_test, X = prepare_data()

    print("✅ Data preparation completed")

    # ========================================================
    # 2. TRAIN ALL MODELS
    # ========================================================

    print("\n[2/4] Training models...")

    trained_models = train_models(
        X_train,
        y_train,
        X
    )

    print("✅ Model training completed")

    # ========================================================
    # 3. EVALUATE MODELS
    # ========================================================

    print("\n[3/4] Evaluating models...")

    results, best_model, best_model_name, best_f1 = evaluate_models(
        trained_models,
        X_test,
        y_test,
        X
    )

    print("✅ Model evaluation completed")

    # ========================================================
    # 4. SAVE BEST MODEL
    # ========================================================

    print("\n[4/4] Saving best model...")

    save_best_model(
        best_model,
        best_model_name,
        best_f1,
        results,
        X_test
    )

    print("\n" + "=" * 70)
    print("TRAINING COMPLETED SUCCESSFULLY")
    print("=" * 70)

    print(f"\n🏆 Best Model : {best_model_name}")
    print(f"🎯 Best F1   : {best_f1:.4f}")

    print("\nGenerated files:")
    print("  ✅ best_irrigation_model.pkl")
    print("  ✅ model_comparison.csv")
    print("  ✅ feature_importance.csv")
    print("  ✅ metrics/")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()