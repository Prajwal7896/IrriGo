from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "rain_data.csv"
TARGET_COLUMN = "water_needed"

def prepare_data():
    print(f"Loading dataset from: {DATA_PATH}")
    data = pd.read_csv(DATA_PATH)
    print(f"Original dataset shape: {data.shape}")

    data = data.drop_duplicates()
    print(f"After removing duplicates: {data.shape}")

    data = data.dropna(subset=[TARGET_COLUMN])

    # Feature Engineering
    data["moisture_diff"] = data["soil_moisture_valley"] - data["soil_moisture_ridge"]
    data["avg_soil_moisture"] = (data["soil_moisture_valley"] + data["soil_moisture_ridge"]) / 2

    X = data.drop(columns=[TARGET_COLUMN])
    y = data[TARGET_COLUMN]

    print(f"Features: {X.shape[1]}")
    print(f"Samples: {X.shape[0]}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    print(f"Training samples: {X_train.shape[0]}")
    print(f"Testing samples: {X_test.shape[0]}")

    numeric_features = X.columns.tolist()
    print(data.groupby("water_needed").mean(numeric_only=True))
    print(data["water_needed"].value_counts())
    print(data.corr(numeric_only=True)["water_needed"].sort_values(ascending=False))
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler())
                ]),
                numeric_features
            )
        ]
    )

    return X_train, X_test, y_train, y_test, X
if __name__ == "__main__":
    prepare_data()