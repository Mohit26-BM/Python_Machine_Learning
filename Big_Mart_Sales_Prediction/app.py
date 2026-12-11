import json
import math
from pathlib import Path

from flask import Flask, render_template, request

app = Flask(__name__)

MODEL = json.loads((Path(__file__).resolve().parent / "model.json").read_text(encoding="utf-8"))
OUTLETS = MODEL["outlets"]
MIN_PRICE = math.floor(MODEL["min_price"])
MAX_PRICE = math.ceil(MODEL["max_price"])


def read_price(text):
    """Return (price, None) or (None, message)."""
    try:
        price = float(text)
    except ValueError:
        price = float("nan")
    if not math.isfinite(price) or not MIN_PRICE <= price <= MAX_PRICE:
        return None, f"Enter a price from {MIN_PRICE} to {MAX_PRICE}, the range in the data."
    return price, None


@app.route("/")
def home():
    text = request.args.get("price", "")
    outlet = request.args.get("outlet", "")
    price = error = prediction = None
    ranking = []

    if "price" in request.args:
        price, error = read_price(text)
        if not error and outlet not in OUTLETS:
            error = "Choose an outlet from the list."
        if not error:
            ranking = sorted(
                ((name, info, price * info["factor"]) for name, info in OUTLETS.items()),
                key=lambda item: item[2],
                reverse=True,
            )
            prediction = price * OUTLETS[outlet]["factor"]

    page = render_template(
        "index.html",
        outlets=OUTLETS,
        selected=outlet,
        price_text=text,
        error=error,
        prediction=prediction,
        ranking=ranking,
        scores=MODEL["scores"],
        rows=MODEL["rows"],
        min_price=MIN_PRICE,
        max_price=MAX_PRICE,
    )
    return page, 400 if error else 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
