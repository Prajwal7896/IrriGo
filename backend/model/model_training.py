from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    ExtraTreesClassifier
)

from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB


# ============================================================
# CREATE PREPROCESSOR
# ============================================================

def create_preprocessor(X):

    numeric_features = X.columns.tolist()

    preprocessor = ColumnTransformer(

        transformers=[

            (
                "num",

                Pipeline(
                    steps=[

                        (
                            "imputer",
                            SimpleImputer(
                                strategy="median"
                            )
                        ),

                        (
                            "scaler",
                            StandardScaler()
                        )

                    ]
                ),

                numeric_features
            )

        ]
    )

    return preprocessor


# ============================================================
# DEFINE MODELS
# ============================================================

def create_models():

    models = {

        "LogisticRegression":
            LogisticRegression(
                max_iter=2000
            ),

        "DecisionTree":
            DecisionTreeClassifier(
                random_state=42
            ),

        "RandomForest":
            RandomForestClassifier(
                n_estimators=200,
                random_state=42,
                n_jobs=-1
            ),

        "ExtraTrees":
            ExtraTreesClassifier(
                n_estimators=200,
                random_state=42,
                n_jobs=-1
            ),

        "GradientBoosting":
            GradientBoostingClassifier(
                random_state=42
            ),

        "SVM":
            SVC(
                probability=True
            ),

        "KNN":
            KNeighborsClassifier(),

        "GaussianNB":
            GaussianNB()
    }

    return models


# ============================================================
# TRAIN MODELS
# ============================================================

def train_models(
    X_train,
    y_train,
    X
):

    models = create_models()

    trained_models = {}

    print(
        f"\nModels to train: {len(models)}"
    )

    for model_name, model in models.items():

        print("\n" + "=" * 70)
        print(f"Training {model_name}")
        print("=" * 70)

        # ----------------------------------------------------
        # Create a fresh preprocessor for each model
        # ----------------------------------------------------

        preprocessor = create_preprocessor(X)

        # ----------------------------------------------------
        # Create pipeline
        # ----------------------------------------------------

        pipeline = Pipeline(

            steps=[

                (
                    "preprocessor",
                    preprocessor
                ),

                (
                    "model",
                    model
                )

            ]
        )

        # ----------------------------------------------------
        # Train
        # ----------------------------------------------------

        pipeline.fit(
            X_train,
            y_train
        )

        # ----------------------------------------------------
        # Store trained model
        # ----------------------------------------------------

        trained_models[model_name] = pipeline

        print(
            f"✅ {model_name} trained successfully"
        )

    return trained_models