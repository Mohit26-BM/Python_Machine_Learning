"""Compare models, then save the one the app serves to rainfall_model.joblib.

Run with:  python train.py

This estimates whether a day with the given readings was rainy. It is not a
forecast: cloud and sunshine are measured over the day itself. `next_day_check`
shows how little the same readings say about tomorrow.

The data is small (366 days), so every score is from 5-fold cross-validation
repeated 20 times, over the same rows for every model.
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import make_scorer, recall_score
from sklearn.model_selection import (
    RepeatedStratifiedKFold,
    TimeSeriesSplit,
    cross_validate,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from schema import FEATURES

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Rainfall.csv"
MODEL_FILE = BASE_DIR / "rainfall_model.joblib"
SERVED = "Logistic Regression"
SEED = 42


def load_data():
    df = pd.read_csv(DATA_FILE)
    df.columns = df.columns.str.strip()
    y = (df["rainfall"].str.strip() == "yes").astype(int)  # 1 = rain
    return df[FEATURES], y


def make_model(model=None):
    if model is None:
        model = LogisticRegression(class_weight="balanced", max_iter=1000)
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), model)


def candidates():
    return {
        SERVED: make_model(),
        "Random Forest": make_model(
            RandomForestClassifier(
                n_estimators=100, max_depth=10, min_samples_split=5,
                class_weight="balanced", random_state=SEED,
            )
        ),
        "XGBoost": make_model(XGBClassifier(random_state=SEED)),
        "Decision Tree": make_model(
            DecisionTreeClassifier(class_weight="balanced", random_state=SEED)
        ),
        "One split on cloud cover": None,
    }


def cross_check(model, X, y):
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=SEED)
    scoring = {
        "accuracy": "accuracy",
        "rain_caught": "recall",
        "dry_caught": make_scorer(recall_score, pos_label=0),
        "roc_auc": "roc_auc",
    }
    result = cross_validate(model, X, y, cv=cv, scoring=scoring)
    return {name: float(result[f"test_{name}"].mean()) for name in scoring}


def next_day_check(X, y):
    """Today's readings against tomorrow's rain, always training on the past."""
    X_today, y_tomorrow = X.iloc[:-1], y.iloc[1:].reset_index(drop=True)
    predicted = cross_validate(
        candidates()["Random Forest"], X_today, y_tomorrow,
        cv=TimeSeriesSplit(n_splits=5), scoring="accuracy",
    )
    return {
        "Always rain": float(y_tomorrow.mean()),
        "Same as today": float((y.to_numpy()[:-1] == y.to_numpy()[1:]).mean()),
        "Random Forest": float(predicted["test_score"].mean()),
    }


def train():
    X, y = load_data()
    comparison = {
        "Always rain": {
            "accuracy": float(y.mean()), "rain_caught": 1.0, "dry_caught": 0.0, "roc_auc": 0.5,
        }
    }
    for name, model in candidates().items():
        if model is None:
            stump = DecisionTreeClassifier(max_depth=1, class_weight="balanced")
            comparison[name] = cross_check(stump, X[["cloud"]], y)
        else:
            comparison[name] = cross_check(model, X, y)

    pipeline = make_model().fit(X, y)
    weights = pipeline[-1].coef_[0]
    return {
        "pipeline": pipeline,
        "comparison": comparison,
        "weights": {name: round(float(w), 3) for name, w in zip(FEATURES, weights)},
        "next_day": next_day_check(X, y),
        "rows": len(y),
        "rain_days": int(y.sum()),
    }


if __name__ == "__main__":
    bundle = train()
    joblib.dump(bundle, MODEL_FILE)
    print(pd.DataFrame(bundle["comparison"]).T.round(3).to_string())
    print(f"\nServed: {SERVED}")
    print("Weights:", bundle["weights"])
    print("Next day:", {k: round(v, 3) for k, v in bundle["next_day"].items()})
