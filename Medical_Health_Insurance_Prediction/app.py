import json
import math
from pathlib import Path

from flask import Flask, render_template, request

app = Flask(__name__)

MODEL = json.loads((Path(__file__).resolve().parent / "model.json").read_text(encoding="utf-8"))

# field: (label, lowest, highest), widened to whole numbers around the data
FIELDS = {
    name: (label, math.floor(MODEL["ranges"][name][0]), math.ceil(MODEL["ranges"][name][1]))
    for name, label in [("age", "Age"), ("bmi", "BMI"), ("children", "Children")]
}


class InvalidInput(ValueError):
    pass


def read_form(form):
    values = {}
    for name, (label, low, high) in FIELDS.items():
        try:
            number = float(form.get(name, ""))
        except ValueError:
            number = float("nan")
        whole = name != "bmi"
        if not math.isfinite(number) or not low <= number <= high or (whole and number != int(number)):
            kind = "a whole number" if whole else "a number"
            raise InvalidInput(f"{label} must be {kind} from {low} to {high}.")
        values[name] = number
    if form.get("smoker") not in ("yes", "no"):
        raise InvalidInput("Choose whether the person smokes.")
    values["smoker"] = form["smoker"]
    return values


def breakdown(values):
    """The parts that add up to the estimate."""
    weights = MODEL["weights"]
    smoker = values["smoker"] == "yes"
    parts = [
        ("Starting amount", MODEL["base"]),
        ("Age", weights["age_squared"] * values["age"] ** 2),
        ("Children", weights["children"] * values["children"]),
    ]
    if smoker:
        parts.append(("Smoking", weights["smoker"]))
        if values["bmi"] >= MODEL["obese_bmi"]:
            parts.append((f"Smoking with BMI {MODEL['obese_bmi']} or more", weights["obese_smoker"]))
    return parts


@app.route("/")
def home():
    submitted = "age" in request.args
    error = None
    parts = []
    if submitted:
        try:
            parts = breakdown(read_form(request.args))
        except InvalidInput as problem:
            error = str(problem)

    page = render_template(
        "index.html",
        fields=FIELDS,
        values=request.args,
        error=error,
        parts=parts,
        total=sum(amount for _, amount in parts),
        scores=MODEL["scores"],
        rows=MODEL["rows"],
        obese_bmi=MODEL["obese_bmi"],
    )
    return page, 400 if error else 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
