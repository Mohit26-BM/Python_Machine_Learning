import math
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from schema import CATEGORICAL, FEATURES, INTERNET_ADD_ONS, NUMERIC

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
bundle = joblib.load(BASE_DIR / "churn_model.joblib")
model = bundle["pipeline"]
THRESHOLD = bundle["threshold"]
# Percent at which a customer is predicted to churn; also where "Low" risk ends.
CHURN_FROM = round(THRESHOLD * 100)

# Form field -> database column
COLUMNS = {
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "tenure": "tenure",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
}


def connect_database():
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
    if not (url and key):
        app.logger.warning("SUPABASE_URL / SUPABASE_KEY not set: predictions will not be saved.")
        return None
    from supabase import create_client

    return create_client(url, key)


supabase = connect_database()


class InvalidInput(ValueError):
    pass


def validate(data):
    """Return the model's fields from a request body, or raise InvalidInput."""
    if not isinstance(data, dict):
        raise InvalidInput("Send the customer details as a JSON object.")

    missing = [field for field in FEATURES if field not in data]
    if missing:
        raise InvalidInput(f"Missing field(s): {', '.join(missing)}")

    clean = {}
    for field, allowed in CATEGORICAL.items():
        value = data[field]
        if isinstance(value, bool) or value not in allowed:
            raise InvalidInput(f"{field} must be one of: {', '.join(map(str, allowed))}")
        clean[field] = int(value) if field == "SeniorCitizen" else value

    for field, (low, high) in NUMERIC.items():
        value = data[field]
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        if not is_number or not math.isfinite(value) or not low <= value <= high:
            raise InvalidInput(f"{field} must be a number from {low} to {high}.")
        clean[field] = value
    if clean["tenure"] != int(clean["tenure"]):
        raise InvalidInput("tenure must be a whole number of months.")
    clean["tenure"] = int(clean["tenure"])

    if (clean["PhoneService"] == "No") != (clean["MultipleLines"] == "No phone service"):
        raise InvalidInput("MultipleLines must be 'No phone service' exactly when PhoneService is 'No'.")
    for field in INTERNET_ADD_ONS:
        if (clean["InternetService"] == "No") != (clean[field] == "No internet service"):
            raise InvalidInput(f"{field} must be 'No internet service' exactly when InternetService is 'No'.")

    return clean


def risk_level(percent):
    if percent >= 80:
        return "Critical"
    if percent >= 60:
        return "High"
    if percent >= CHURN_FROM:
        return "Medium"
    return "Low"


@app.route("/")
def home():
    return render_template(
        "index.html",
        model_name=bundle["name"],
        metrics=bundle["metrics"],
        baseline=bundle["baseline_accuracy"],
        rows=bundle["rows"],
        churn_from=CHURN_FROM,
    )


@app.route("/predict", methods=["POST"])
def predict():
    try:
        customer = validate(request.get_json(silent=True))
    except InvalidInput as error:
        return jsonify({"error": str(error)}), 400

    try:
        probability = float(model.predict_proba(pd.DataFrame([customer])[FEATURES])[0, 1])
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "The prediction failed. Please try again."}), 500

    percent = round(probability * 100, 2)
    result = {
        "prediction": "Churn" if probability >= THRESHOLD else "No Churn",
        "churn_probability": percent,
        # Taken from the unrounded value so it always agrees with the prediction.
        "risk_level": risk_level(probability * 100),
    }

    if supabase is not None:
        row = {column: customer[field] for field, column in COLUMNS.items()}
        try:
            supabase.table("churn_predictions").insert({**row, **result}).execute()
        except Exception:
            app.logger.exception("Could not save the prediction")

    return jsonify(result)


def fetch_all(columns, page_size=1000):
    """Supabase returns at most 1000 rows per request, so read page by page."""
    records = []
    while True:
        page = (
            supabase.table("churn_predictions")
            .select(columns)
            .order("created_at", desc=False)
            .range(len(records), len(records) + page_size - 1)
            .execute()
            .data
        )
        records.extend(page)
        if len(page) < page_size:
            return records


@app.route("/history")
def history():
    rows = []
    if supabase is not None:
        try:
            response = (
                supabase.table("churn_predictions")
                .select("churn_probability, prediction, risk_level, created_at")
                .order("created_at", desc=True)
                .limit(20)
                .execute()
            )
            rows = [
                (r["churn_probability"], r["prediction"], r["risk_level"], r["created_at"])
                for r in response.data
            ]
        except Exception:
            app.logger.exception("Could not read the history")
    return render_template("history.html", rows=rows)


@app.route("/dashboard")
def dashboard():
    records = []
    if supabase is not None:
        try:
            records = fetch_all("churn_probability, risk_level")
        except Exception:
            app.logger.exception("Could not read the summary")

    total = len(records)
    distribution = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
    for record in records:
        if record["risk_level"] in distribution:
            distribution[record["risk_level"]] += 1

    return render_template(
        "dashboard.html",
        total=total,
        avg_prob=round(sum(r["churn_probability"] for r in records) / total, 2) if total else 0,
        high_risk=sum(1 for r in records if r["churn_probability"] >= 60),
        distribution=distribution,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
