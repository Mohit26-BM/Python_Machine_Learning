"""Train the churn model and save it to churn_model.joblib.

Run with:  python train.py

The test set is used once, at the end. The model and the decision threshold are
both chosen by cross-validation on the training set.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from schema import CATEGORICAL, FEATURES, NUMERIC

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
MODEL_FILE = BASE_DIR / "churn_model.joblib"
SEED = 42


def load_data():
    df = pd.read_csv(DATA_FILE)
    # TotalCharges is blank for the customers with tenure 0: nothing billed yet.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
    X = df[FEATURES]
    y = (df["Churn"] == "Yes").astype(int)
    return X, y


def split_data():
    X, y = load_data()
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)


def make_pipeline(model):
    prepare = ColumnTransformer(
        [
            ("numeric", StandardScaler(), list(NUMERIC)),
            ("categorical", OneHotEncoder(categories=list(CATEGORICAL.values())), list(CATEGORICAL)),
        ]
    )
    return Pipeline([("prepare", prepare), ("model", model)])


def candidates():
    return {
        "Logistic regression": make_pipeline(LogisticRegression(max_iter=2000)),
        "XGBoost (shallow)": make_pipeline(
            XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.03, random_state=SEED)
        ),
    }


def out_of_fold(pipeline, X, y):
    """Probability for every training row from a model that never saw that row."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    return cross_val_predict(pipeline, X, y, cv=cv, method="predict_proba")[:, 1]


def best_threshold(y, probabilities):
    thresholds = np.round(np.arange(0.10, 0.90, 0.01), 2)
    scores = [f1_score(y, probabilities >= t) for t in thresholds]
    return float(thresholds[int(np.argmax(scores))])


def evaluate(y, probabilities, threshold):
    predicted = probabilities >= threshold
    return {
        "accuracy": float(accuracy_score(y, predicted)),
        "precision": float(precision_score(y, predicted)),
        "recall": float(recall_score(y, predicted)),
        "f1": float(f1_score(y, predicted)),
        "roc_auc": float(roc_auc_score(y, probabilities)),
        "pr_auc": float(average_precision_score(y, probabilities)),
    }


def train():
    X_train, X_test, y_train, y_test = split_data()

    results = {}
    for name, pipeline in candidates().items():
        probabilities = out_of_fold(pipeline, X_train, y_train)
        results[name] = (average_precision_score(y_train, probabilities), probabilities)
        print(f"{name}: cross-validation PR-AUC {results[name][0]:.3f}")

    name = max(results, key=lambda key: results[key][0])
    threshold = best_threshold(y_train, results[name][1])
    pipeline = candidates()[name].fit(X_train, y_train)
    metrics = evaluate(y_test, pipeline.predict_proba(X_test)[:, 1], threshold)

    return {
        "pipeline": pipeline,
        "name": name,
        "threshold": threshold,
        "metrics": metrics,
        "baseline_accuracy": float(1 - y_test.mean()),
        "rows": len(X_train) + len(X_test),
        "cv_pr_auc": {key: float(value[0]) for key, value in results.items()},
    }


if __name__ == "__main__":
    bundle = train()
    joblib.dump(bundle, MODEL_FILE)
    print(f"\nChosen: {bundle['name']}, threshold {bundle['threshold']:.2f}")
    print("Test set:", {key: round(value, 3) for key, value in bundle["metrics"].items()})
    print(f"Baseline accuracy (always 'No Churn'): {bundle['baseline_accuracy']:.3f}")
    print(f"Saved {MODEL_FILE.name}")
