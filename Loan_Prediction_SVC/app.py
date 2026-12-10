import math
import os

import joblib
import pandas as pd
from flask import Flask, request, jsonify, render_template

from schema import CATEGORICAL, FEATURES, NUMERIC

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# ── Load Model ─────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
bundle = joblib.load(os.path.join(BASE_DIR, "loan_model.joblib"))
model = bundle["pipeline"]


# ── Supabase ───────────────────────────────────────────────────────────────────
def connect_database():
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
    if not (url and key):
        app.logger.warning("SUPABASE_URL / SUPABASE_KEY not set: predictions will not be saved.")
        return None
    from supabase import create_client

    return create_client(url, key)


supabase = connect_database()


# ── Input validation ───────────────────────────────────────────────────────────
class InvalidInput(ValueError):
    pass


# model column -> request field
FIELDS = {
    "Married": "married",
    "Education": "education",
    "Self_Employed": "self_employed",
    "Property_Area": "property_area",
    "Dependents": "dependents",
    "ApplicantIncome": "applicant_income",
    "CoapplicantIncome": "coapplicant_income",
    "LoanAmount": "loan_amount",
    "Loan_Amount_Term": "loan_term",
    "Credit_History": "credit_history",
}


def validate(data):
    """Turn a request body into the model's columns, or raise InvalidInput."""
    if not isinstance(data, dict):
        raise InvalidInput("Send the application details as a JSON object.")

    missing = [field for field in FIELDS.values() if field not in data]
    if missing:
        raise InvalidInput(f"Missing field(s): {', '.join(missing)}")

    row = {}
    for column, allowed in CATEGORICAL.items():
        value = data[FIELDS[column]]
        if value not in allowed:
            raise InvalidInput(f"{FIELDS[column]} must be one of: {', '.join(allowed)}")
        row[column] = value

    for column, (low, high) in NUMERIC.items():
        field, value = FIELDS[column], data[FIELDS[column]]
        if column == "Dependents" and value == "3+":
            value = 3
        try:
            number = float("nan") if isinstance(value, bool) else float(value)
        except (TypeError, ValueError):
            number = float("nan")
        if not math.isfinite(number) or not low <= number <= high:
            raise InvalidInput(f"{field} must be a number from {low} to {high}.")
        row[column] = number

    for column in ("Dependents", "Credit_History"):
        if row[column] != int(row[column]):
            raise InvalidInput(f"{FIELDS[column]} must be a whole number.")
    return row


def score(row):
    approval = float(model.predict_proba(pd.DataFrame([row])[FEATURES])[0, 1])
    label = "Approved" if approval >= 0.5 else "Rejected"
    return label, round(max(approval, 1 - approval) * 100, 1)


# ── Routes ─────────────────────────────────────────────────────────────────────


@app.route("/")
def home():
    return render_template(
        "index.html",
        comparison=bundle["comparison"],
        confusion=bundle["confusion"],
        rows=bundle["rows"],
        features=len(FEATURES),
    )


@app.route("/predict", methods=["GET"])
def predict_page():
    return render_template("predict.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        row = validate(request.get_json(silent=True))
    except InvalidInput as error:
        return jsonify({"error": str(error)}), 400

    try:
        result_label, confidence = score(row)
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "The prediction failed. Please try again."}), 500

    if supabase is not None:
        record = {FIELDS[column]: value for column, value in row.items()}
        # Stored as before: 3 or more dependents is saved as 4.
        record["dependents"] = 4 if row["Dependents"] == 3 else int(row["Dependents"])
        record.update(prediction=result_label, confidence=confidence)
        try:
            supabase.table("loan_predictions").insert(record).execute()
        except Exception:
            app.logger.exception("Could not save the prediction")

    return jsonify({"prediction": result_label, "confidence": confidence})


@app.route("/dashboard")
def dashboard():
    try:
        if supabase is None:
            raise RuntimeError("storage is not configured")
        response = (
            supabase.table("loan_predictions")
            .select(
                "prediction, confidence, property_area, education, applicant_income, credit_history"
            )
            .order("created_at", desc=False)
            .execute()
        )
        records = response.data

        # Fetch last 15 for history table
        history_resp = (
            supabase.table("loan_predictions")
            .select("*")
            .order("created_at", desc=True)
            .limit(15)
            .execute()
        )
        history_rows = history_resp.data

        total = len(records)
        approved = sum(1 for r in records if r["prediction"] == "Approved")
        rejected = total - approved
        avg_conf = (
            round(sum(r["confidence"] for r in records) / total, 1) if total else 0
        )
        avg_income = (
            round(sum(r["applicant_income"] for r in records) / total, 0)
            if total
            else 0
        )

        area_counts = {"Urban": 0, "Semiurban": 0, "Rural": 0}
        for r in records:
            a = r["property_area"]
            if a in area_counts:
                area_counts[a] += 1

        edu_counts = {"Graduate": 0, "Not Graduate": 0}
        for r in records:
            e = r["education"]
            if e in edu_counts:
                edu_counts[e] += 1

        good_credit_approved = sum(
            1
            for r in records
            if r["credit_history"] == 1.0 and r["prediction"] == "Approved"
        )
        good_credit_rejected = sum(
            1
            for r in records
            if r["credit_history"] == 1.0 and r["prediction"] == "Rejected"
        )
        bad_credit_approved = sum(
            1
            for r in records
            if r["credit_history"] == 0.0 and r["prediction"] == "Approved"
        )
        bad_credit_rejected = sum(
            1
            for r in records
            if r["credit_history"] == 0.0 and r["prediction"] == "Rejected"
        )

        predictions_timeline = [r["prediction"] for r in records]

    except Exception as e:
        print(f"Dashboard error: {e}")
        total = approved = rejected = avg_conf = avg_income = 0
        area_counts = {"Urban": 0, "Semiurban": 0, "Rural": 0}
        edu_counts = {"Graduate": 0, "Not Graduate": 0}
        good_credit_approved = good_credit_rejected = bad_credit_approved = (
            bad_credit_rejected
        ) = 0
        predictions_timeline = []
        history_rows = []  # ← fallback added here

    return render_template(
        "dashboard.html",
        total=total,
        approved=approved,
        rejected=rejected,
        avg_conf=avg_conf,
        avg_income=int(avg_income),
        area_counts=area_counts,
        edu_counts=edu_counts,
        good_credit_approved=good_credit_approved,
        good_credit_rejected=good_credit_rejected,
        bad_credit_approved=bad_credit_approved,
        bad_credit_rejected=bad_credit_rejected,
        predictions_timeline=predictions_timeline,
        history_rows=history_rows,  # ← added here
    )


@app.route("/simulate")
def simulate_page():
    return render_template("simulate.html")


@app.route("/api/simulate", methods=["POST"])
def simulate():
    """Same checks and model as /predict, but nothing is saved."""
    try:
        row = validate(request.get_json(silent=True))
    except InvalidInput as error:
        return jsonify({"error": str(error)}), 400
    result_label, confidence = score(row)
    return jsonify({"prediction": result_label, "confidence": confidence})


@app.route("/insights")
def insights():
    ranked = sorted(bundle["effects"].items(), key=lambda item: abs(item[1]), reverse=True)
    return render_template(
        "insights.html",
        effects=ranked,
        coefficients=dict(ranked),
        scores=bundle["comparison"]["Logistic Regression"],
        rows=bundle["rows"],
    )


# ── Run ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
