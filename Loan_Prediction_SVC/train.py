"""Compare models, then save the one the app serves to loan_model.joblib.

Run with:  python train.py

The data is small (614 rows), so one test split is mostly luck. Every score here
is from 5-fold cross-validation repeated 20 times, and is shown next to a single
rule: "reject if the credit history is bad".
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, make_scorer, precision_score, recall_score
from sklearn.model_selection import (
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_val_predict,
    cross_validate,
)
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from schema import CATEGORICAL, FEATURES, LABELS, NUMERIC

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "loan.csv"
MODEL_FILE = BASE_DIR / "loan_model.joblib"
SERVED = "Logistic Regression"
SEED = 42

SCORING = {
    "accuracy": "accuracy",
    "rejections_caught": make_scorer(recall_score, pos_label=0),
    "rejections_right": make_scorer(precision_score, pos_label=0, zero_division=0),
    "roc_auc": "roc_auc",
}


def load_data():
    df = pd.read_csv(DATA_FILE)
    df["Dependents"] = pd.to_numeric(df["Dependents"].replace("3+", "3"))
    y = (df["Loan_Status"] == "Y").astype(int)  # 1 = approved
    return df[FEATURES], y


def make_model(model=None):
    """Fill gaps, encode, put every column on one scale, then classify."""
    encode = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(categories=list(CATEGORICAL.values()), drop="if_binary"),
    )
    prepare = ColumnTransformer(
        [
            ("categorical", encode, list(CATEGORICAL)),
            ("numeric", SimpleImputer(strategy="median"), list(NUMERIC)),
        ],
        sparse_threshold=0,
    )
    if model is None:
        model = LogisticRegression(class_weight="balanced", max_iter=1000)
    return Pipeline([("prepare", prepare), ("scale", StandardScaler()), ("model", model)])


def candidates():
    return {
        SERVED: make_model(),
        "Logistic Regression, unweighted": make_model(LogisticRegression(max_iter=1000)),
        "Random Forest": make_model(
            RandomForestClassifier(class_weight="balanced", random_state=SEED)
        ),
    }


def cross_check(pipeline, X, y):
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=SEED)
    scores = cross_validate(pipeline, X, y, cv=cv, scoring=SCORING)
    return {name: float(scores[f"test_{name}"].mean()) for name in SCORING}


def rule_scores(X, y):
    """Reject when the credit history is bad; treat a missing one as good."""
    approved = X["Credit_History"].fillna(1).astype(int)
    return {
        "accuracy": float((approved == y).mean()),
        "rejections_caught": float(recall_score(y, approved, pos_label=0)),
        "rejections_right": float(precision_score(y, approved, pos_label=0)),
        "roc_auc": None,
    }


def effects(pipeline):
    """Weight of each input on the approval score, comparable because all are scaled."""
    names = pipeline.named_steps["prepare"].transformers_[0][1][-1].get_feature_names_out(
        list(CATEGORICAL)
    )
    labels = []
    for name in names:
        column = next(c for c in CATEGORICAL if name.startswith(c + "_"))
        if len(CATEGORICAL[column]) == 2:
            labels.append(LABELS[column])
        else:
            labels.append(f"{LABELS[column]}: {name[len(column) + 1:]}")
    labels += [LABELS[column] for column in NUMERIC]
    weights = pipeline.named_steps["model"].coef_[0]
    return {label: round(float(weight), 3) for label, weight in zip(labels, weights)}


def train():
    X, y = load_data()
    comparison = {
        "Approve everyone": {
            "accuracy": float(y.mean()),
            "rejections_caught": 0.0,
            "rejections_right": None,
            "roc_auc": 0.5,
        },
        "Rule: reject bad credit history": rule_scores(X, y),
    }
    comparison.update({name: cross_check(model, X, y) for name, model in candidates().items()})

    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    matrix = confusion_matrix(y, cross_val_predict(make_model(), X, y, cv=folds))

    pipeline = make_model().fit(X, y)
    return {
        "pipeline": pipeline,
        "comparison": comparison,
        "confusion": np.asarray(matrix).tolist(),
        "effects": effects(pipeline),
        "rows": len(y),
    }


if __name__ == "__main__":
    bundle = train()
    joblib.dump(bundle, MODEL_FILE)
    print(pd.DataFrame(bundle["comparison"]).T.to_string())
    print(f"\nServed: {SERVED}. Saved {MODEL_FILE.name}")
