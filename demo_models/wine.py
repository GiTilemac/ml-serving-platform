"""Train a small classifier on the Wine dataset and register it in MLflow as the champion."""

import os

import mlflow
from mlflow.models import infer_signature
from sklearn.datasets import load_wine
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODEL_NAME = "wine-classifier"


def main() -> None:
    os.environ.setdefault("MLFLOW_TRACKING_URI", "http://localhost:5000")
    X, y = load_wine(return_X_y=True, as_frame=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=0
    )

    model = make_pipeline(StandardScaler(), LogisticRegression())
    model.fit(X_train, y_train)

    mlflow.set_experiment("demo-models")
    with mlflow.start_run(run_name=MODEL_NAME):
        mlflow.log_metric("test_accuracy", model.score(X_test, y_test))
        info = mlflow.sklearn.log_model(
            model,
            name=MODEL_NAME,
            signature=infer_signature(X_train, model.predict(X_train)),
            input_example=X_train.head(2),
            registered_model_name=MODEL_NAME,
        )

    version = info.registered_model_version
    mlflow.MlflowClient().set_registered_model_alias(MODEL_NAME, "champion", version)
    print(f"Registered {MODEL_NAME} version {version} as champion")


if __name__ == "__main__":
    main()
