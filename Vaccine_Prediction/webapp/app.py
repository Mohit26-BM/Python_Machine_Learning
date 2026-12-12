"""
H1N1 vaccine uptake predictor: a small Flask app.

Loads the XGBoost model, scaler, column order and decision threshold saved by
vaccine_prediction.ipynb.

    python webapp/app.py        then open http://127.0.0.1:5000
"""

import json
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from xgboost import XGBClassifier

BASE_DIR = Path(__file__).resolve().parent.parent  # Vaccine Prediction folder
MODEL_PATH = BASE_DIR / "xgb_model.json"
SCALER_PATH = BASE_DIR / "scaler.joblib"
FEATURE_COLUMNS_PATH = BASE_DIR / "feature_columns.json"
INFO_PATH = BASE_DIR / "model_info.json"

with open(INFO_PATH) as f:
    MODEL_INFO = json.load(f)

CATEGORICAL_COLS = [
    "age_bracket", "qualification", "race", "sex", "income_level",
    "marital_status", "housing_status", "employment", "census_msa",
]

NUMERIC_COLS = [
    "h1n1_worry", "h1n1_awareness", "antiviral_medication", "contact_avoidance",
    "bought_face_mask", "wash_hands_frequently", "avoid_large_gatherings",
    "reduced_outside_home_cont", "avoid_touch_face", "dr_recc_h1n1_vacc",
    "dr_recc_seasonal_vacc", "chronic_medic_condition", "cont_child_undr_6_mnths",
    "is_health_worker", "has_health_insur", "is_h1n1_vacc_effective",
    "is_h1n1_risky", "sick_from_h1n1_vacc", "is_seas_vacc_effective",
    "is_seas_risky", "sick_from_seas_vacc", "no_of_adults", "no_of_children",
]

# the answers each field accepts: a range for numbers, a list for categories
NUMERIC_RANGES = {col: (0, 1) for col in NUMERIC_COLS}
NUMERIC_RANGES.update({"h1n1_worry": (0, 3), "h1n1_awareness": (0, 2), "no_of_adults": (0, 3), "no_of_children": (0, 3)})
NUMERIC_RANGES.update({col: (1, 5) for col in [
    "is_h1n1_vacc_effective", "is_h1n1_risky", "sick_from_h1n1_vacc",
    "is_seas_vacc_effective", "is_seas_risky", "sick_from_seas_vacc"]})

CATEGORIES = {
    "age_bracket": ["18 - 34 Years", "35 - 44 Years", "45 - 54 Years", "55 - 64 Years", "65+ Years"],
    "qualification": ["< 12 Years", "12 Years", "Some College", "College Graduate"],
    "race": ["White", "Black", "Hispanic", "Other or Multiple"],
    "sex": ["Female", "Male"],
    "income_level": ["Below Poverty", "<= $75,000, Above Poverty", "> $75,000"],
    "marital_status": ["Married", "Not Married"],
    "housing_status": ["Own", "Rent"],
    "employment": ["Employed", "Not in Labor Force", "Unemployed"],
    "census_msa": ["Non-MSA", "MSA, Not Principle  City", "MSA, Principle City"],
}

app = Flask(__name__)


def problems(raw) -> list[str]:
    """Why a request cannot be scored (empty when it can)."""
    if not isinstance(raw, dict):
        return ["send a JSON object"]
    found = []
    for col, (low, high) in NUMERIC_RANGES.items():
        value = raw.get(col)
        if not isinstance(value, (int, float)) or not low <= value <= high:
            found.append(f"{col} must be a number from {low} to {high}")
    for col, allowed in CATEGORIES.items():
        if raw.get(col) not in allowed:
            found.append(f"{col} must be one of: {', '.join(allowed)}")
    return found

with open(FEATURE_COLUMNS_PATH) as f:
    feature_columns = json.load(f)

scaler = joblib.load(SCALER_PATH)

model = XGBClassifier()
model.load_model(MODEL_PATH)


def build_feature_row(raw: dict) -> pd.DataFrame:
    row = {col: float(raw[col]) for col in NUMERIC_COLS}
    row.update({col: raw[col] for col in CATEGORICAL_COLS})

    row_df = pd.DataFrame([row])
    row_encoded = pd.get_dummies(row_df, columns=CATEGORICAL_COLS)
    row_encoded = row_encoded.reindex(columns=feature_columns, fill_value=0)

    return row_encoded


@app.route("/")
def index():
    return render_template("index.html", info=MODEL_INFO)


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True)

    found = problems(payload)
    if found:
        return jsonify({"error": "; ".join(found)}), 400

    row = build_feature_row(payload)
    scaled = scaler.transform(row)

    probability = float(model.predict_proba(scaled)[0, 1])
    threshold = MODEL_INFO["threshold"]

    return jsonify({
        "probability": probability,
        "prediction": probability >= threshold,
        "threshold": threshold,
    })


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")   # the debugger must stay off in public
