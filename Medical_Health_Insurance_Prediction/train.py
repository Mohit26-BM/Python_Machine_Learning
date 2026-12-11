"""Fit the cost formula and save it to model.json.

    charges = base + a x age^2 + b x children + c (if a smoker)
              + d (if a smoker with BMI 30 or more)

Run with:  python train.py

The formula is as accurate as the larger models compared in the notebook.
"""

import json
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import RepeatedKFold, cross_validate

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "insurance.csv"
MODEL_FILE = BASE_DIR / "model.json"
OBESE_BMI = 30


def load_data():
    return pd.read_csv(DATA_FILE).drop_duplicates().reset_index(drop=True)


def formula_terms(df):
    smoker = df["smoker"] == "yes"
    return pd.DataFrame(
        {
            "age_squared": df["age"] ** 2,
            "children": df["children"],
            "smoker": smoker.astype(int),
            "obese_smoker": (smoker & (df["bmi"] >= OBESE_BMI)).astype(int),
        }
    )


def score(model, X, y):
    """Average R2 and MAE over 5 folds, repeated 10 times."""
    result = cross_validate(
        model, X, y,
        cv=RepeatedKFold(n_splits=5, n_repeats=10, random_state=42),
        scoring={"r2": "r2", "mae": "neg_mean_absolute_error"},
    )
    return {"r2": float(result["test_r2"].mean()), "mae": float(-result["test_mae"].mean())}


def train():
    df = load_data()
    X, y = formula_terms(df), df["charges"]
    fitted = LinearRegression().fit(X, y)
    return {
        "base": round(float(fitted.intercept_), 2),
        "weights": {name: round(float(w), 4) for name, w in zip(X.columns, fitted.coef_)},
        "obese_bmi": OBESE_BMI,
        "scores": score(LinearRegression(), X, y),
        "rows": len(df),
        "ranges": {
            name: [float(df[name].min()), float(df[name].max())]
            for name in ["age", "bmi", "children"]
        },
    }


if __name__ == "__main__":
    model = train()
    MODEL_FILE.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    print("base", model["base"], model["weights"])
    print({key: round(value, 3) for key, value in model["scores"].items()})
    print(f"Saved {MODEL_FILE.name}")
