import math
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from schema import FEATURES, FIELDS

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
bundle = joblib.load(BASE_DIR / "rainfall_model.joblib")
model = bundle["pipeline"]


def connect_database():
    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
    if not (url and key):
        app.logger.warning("SUPABASE_URL / SUPABASE_KEY not set: predictions will not be saved.")
        return None
    from supabase import create_client

    return create_client(url, key)


supabase = connect_database()


class InvalidInput(ValueError):
    pass


def validate(data):
    """Return the readings as numbers, or raise InvalidInput."""
    if not hasattr(data, "get"):
        raise InvalidInput("Send the weather readings as a JSON object.")

    missing = [FIELDS[name][0] for name in FEATURES if data.get(name) in (None, "")]
    if missing:
        raise InvalidInput(f"Missing: {', '.join(missing)}")

    readings = {}
    for name, (label, unit, low, high) in FIELDS.items():
        value = data.get(name)
        try:
            number = float("nan") if isinstance(value, bool) else float(value)
        except (TypeError, ValueError):
            number = float("nan")
        if not math.isfinite(number) or not low <= number <= high:
            raise InvalidInput(f"{label} must be a number from {low} to {high} {unit}.")
        readings[name] = number

    return readings


def estimate(readings):
    score = float(model.predict_proba(pd.DataFrame([readings])[FEATURES])[0, 1])
    text = "Rainfall Expected" if score >= 0.5 else "No Rainfall Expected"
    return text, round(score * 100, 2)


@app.route("/")
def home():
    weights = sorted(bundle["weights"].items(), key=lambda item: abs(item[1]), reverse=True)
    return render_template(
        "home.html",
        comparison=bundle["comparison"],
        next_day=bundle["next_day"],
        weights=weights,
        largest=abs(weights[0][1]),
        fields=FIELDS,
        rows=bundle["rows"],
        rain_days=bundle["rain_days"],
    )


@app.route("/predict")
def predict_page():
    return render_template("predict.html")


@app.route("/result", methods=["POST"])
def result():
    try:
        readings = validate(request.form)
    except InvalidInput as error:
        return render_template("predict.html", error=str(error)), 400

    text, score = estimate(readings)

    if supabase is not None:
        try:
            supabase.table("rain_predictions").insert(
                {**readings, "prediction": text, "probability": score}
            ).execute()
        except Exception:
            app.logger.exception("Could not save the prediction")

    return render_template("result.html", prediction=text, probability=score)


@app.route("/whatif")
def whatif_page():
    return render_template("whatif.html")


@app.route("/api/predict", methods=["POST"])
def api_predict():
    try:
        readings = validate(request.get_json(silent=True))
    except InvalidInput as error:
        return jsonify({"error": str(error)}), 400
    text, score = estimate(readings)
    return jsonify({"prediction": text, "probability": score})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
