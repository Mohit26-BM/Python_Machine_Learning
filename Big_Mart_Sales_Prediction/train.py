"""Fit the sales formula and save it to model.json.

    predicted sales = item price (MRP) x the factor for the outlet

Run with:  python train.py

One number per outlet predicts sales as well as or better than the larger models
compared in the notebook.
"""

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Train.csv"
MODEL_FILE = BASE_DIR / "model.json"


def load_data():
    return pd.read_csv(DATA_FILE)


def outlet_factors(df):
    """Total sales divided by total price, for each outlet."""
    totals = df.groupby("Outlet_Identifier")[["Item_Outlet_Sales", "Item_MRP"]].sum()
    return totals["Item_Outlet_Sales"] / totals["Item_MRP"]


def predict(df, factors):
    return df["Item_MRP"] * df["Outlet_Identifier"].map(factors)


def cross_validate(df, predictor):
    """Average R2 and MAE over 5 folds. `predictor(train, test)` returns predictions."""
    scores = []
    for train_rows, test_rows in KFold(n_splits=5, shuffle=True, random_state=42).split(df):
        train, test = df.iloc[train_rows], df.iloc[test_rows]
        predicted = predictor(train, test)
        actual = test["Item_Outlet_Sales"]
        scores.append((r2_score(actual, predicted), mean_absolute_error(actual, predicted)))
    r2, mae = pd.DataFrame(scores).mean()
    return {"r2": float(r2), "mae": float(mae)}


def train():
    df = load_data()
    outlets = df.groupby("Outlet_Identifier")[["Outlet_Type", "Outlet_Location_Type"]].first()
    factors = outlet_factors(df)
    return {
        "outlets": {
            name: {
                "type": outlets.at[name, "Outlet_Type"],
                "tier": outlets.at[name, "Outlet_Location_Type"],
                "factor": round(float(factors[name]), 4),
            }
            for name in factors.index
        },
        "scores": cross_validate(df, lambda a, b: predict(b, outlet_factors(a))),
        "rows": len(df),
        "min_price": float(df["Item_MRP"].min()),
        "max_price": float(df["Item_MRP"].max()),
    }


if __name__ == "__main__":
    model = train()
    MODEL_FILE.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    print({key: round(value, 3) for key, value in model["scores"].items()})
    print(f"Saved {MODEL_FILE.name}")
