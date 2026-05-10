import joblib
import pandas as pd
import os

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    ExtraTreesClassifier,
)
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB

DATA_PATH = "rain_data.csv"
TARGET_COLUMN = "water_needed"

data = pd.read_csv(DATA_PATH)
data = data.drop_duplicates()
data = data.dropna(subset=[TARGET_COLUMN])

data["moisture_diff"] = (
    data["soil_moisture_valley"] - data["soil_moisture_ridge"]
)

data["avg_soil_moisture"] = (
    data["soil_moisture_valley"] + data["soil_moisture_ridge"]
) / 2

X = data.drop(columns=[TARGET_COLUMN])
y = data[TARGET_COLUMN]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

numeric_features = X.columns.tolist()

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]
            ),
            numeric_features,
        )
    ]
)

models = {
    "LogisticRegression": LogisticRegression(max_iter=2000),
    "DecisionTree": DecisionTreeClassifier(random_state=42),
    "RandomForest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    ),
    "ExtraTrees": ExtraTreesClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    ),
    "GradientBoosting": GradientBoostingClassifier(random_state=42),
    "SVM": SVC(probability=True),
    "KNN": KNeighborsClassifier(),
    "GaussianNB": GaussianNB(),
}

os.makedirs("metrics", exist_ok=True)

results = []
best_model = None
best_f1 = -1
best_model_name = ""

for model_name, model in models.items():
    print(f"\n{'=' * 70}")
    print(f"Training {model_name}")
    print(f"{'=' * 70}")

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(
        y_test,
        y_pred,
        average="weighted",
        zero_division=0
    )
    recall = recall_score(
        y_test,
        y_pred,
        average="weighted",
        zero_division=0
    )
    f1 = f1_score(
        y_test,
        y_pred,
        average="weighted",
        zero_division=0
    )

    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1 Score : {f1:.4f}")

    report = classification_report(
        y_test,
        y_pred,
        zero_division=0
    )

    matrix = confusion_matrix(y_test, y_pred)

    print("\nClassification Report:")
    print(report)

    print("\nConfusion Matrix:")
    print(matrix)

    metrics_df = pd.DataFrame({
        "Metric": ["Accuracy", "Precision", "Recall", "F1 Score"],
        "Value": [accuracy, precision, recall, f1]
    })

    metrics_df.to_csv(
        f"metrics/{model_name}_metrics.csv",
        index=False
    )

    with open(f"metrics/{model_name}_classification_report.txt", "w") as f:
        f.write(report)

    pd.DataFrame(matrix).to_csv(
        f"metrics/{model_name}_confusion_matrix.csv",
        index=False
    )

    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

    if f1 > best_f1:
        best_f1 = f1
        best_model = pipeline
        best_model_name = model_name

results_df = pd.DataFrame(results)
results_df = results_df.sort_values(
    by="F1 Score",
    ascending=False
).reset_index(drop=True)

print(f"\n{'=' * 70}")
print("FINAL MODEL COMPARISON")
print(f"{'=' * 70}")
print(results_df)

results_df.to_csv("model_comparison.csv", index=False)

print(f"\nBest Model: {best_model_name}")
print(f"Best F1 Score: {best_f1:.4f}")

joblib.dump(best_model, "best_irrigation_model.pkl")

print("Saved best model to best_irrigation_model.pkl")

if hasattr(best_model.named_steps["model"], "feature_importances_"):
    importances = best_model.named_steps["model"].feature_importances_

    feature_importance_df = pd.DataFrame({
        "Feature": X.columns,
        "Importance": importances
    }).sort_values("Importance", ascending=False)

    feature_importance_df.to_csv(
        "feature_importance.csv",
        index=False
    )

    print("\nTop Feature Importances:")
    print(feature_importance_df.head(20))

sample = X_test.iloc[[0]]
prediction = best_model.predict(sample)[0]

print("\nSample Prediction:")
print(sample)
print(f"\nPredicted water_needed: {prediction}")

print("\nTraining completed successfully.")
print("All individual metrics saved in the 'metrics/' folder.")