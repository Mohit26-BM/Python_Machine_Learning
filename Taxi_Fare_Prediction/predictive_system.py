"""
Taxifare Predictive System
---------------------------
Interactive CLI: enter raw trip details, get a predicted fare.

Uses the trained XGBoost model (xgb_model.json) — the best performer
from taxi_fare_prediction.ipynb (lowest RMSE/MAE of the three models tried).

Run with:
    python predictive_system.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

HERE = Path(__file__).resolve().parent
MODEL_PATH = HERE / "xgb_model.json"
FEATURE_COLUMNS_PATH = HERE / "feature_columns.json"

# Same NYC bounding box used when cleaning the training data.
LON_RANGE = (-74.3, -73.7)
LAT_RANGE = (40.5, 40.9)
DATA_YEARS = (2009, 2015)


def haversine_km(lon1, lat1, lon2, lat2):
    r = 6371  # Earth radius in km
    lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))
    return r * c


def prompt_float(label, lo=None, hi=None):
    while True:
        raw = input(f"{label}: ").strip()
        try:
            val = float(raw)
        except ValueError:
            print("  Please enter a number.")
            continue
        if lo is not None and hi is not None and not (lo <= val <= hi):
            print(f"  Must be between {lo} and {hi}.")
            continue
        return val


def prompt_int(label, lo, hi):
    while True:
        raw = input(f"{label}: ").strip()
        try:
            val = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if not (lo <= val <= hi):
            print(f"  Must be between {lo} and {hi}.")
            continue
        return val


def prompt_datetime(label):
    while True:
        raw = input(f"{label} (YYYY-MM-DD HH:MM:SS): ").strip()
        try:
            return pd.to_datetime(raw)
        except (ValueError, TypeError):
            print("  Could not parse that datetime. Example: 2015-06-15 17:30:00")


def collect_trip_details():
    print("Enter trip details.", flush=True)
    print("(NYC longitude is around -73.98, latitude is around 40.75)", flush=True)
    print("", flush=True)

    pickup_dt = prompt_datetime("Pickup datetime, New York time")
    pickup_lon = prompt_float(f"Pickup longitude ({LON_RANGE[0]} to {LON_RANGE[1]})", *LON_RANGE)
    pickup_lat = prompt_float(f"Pickup latitude ({LAT_RANGE[0]} to {LAT_RANGE[1]})", *LAT_RANGE)
    dropoff_lon = prompt_float(f"Dropoff longitude ({LON_RANGE[0]} to {LON_RANGE[1]})", *LON_RANGE)
    dropoff_lat = prompt_float(f"Dropoff latitude ({LAT_RANGE[0]} to {LAT_RANGE[1]})", *LAT_RANGE)
    passengers = prompt_int("Passenger count (1-6)", 1, 6)

    return {
        "pickup_dt": pickup_dt,
        "pickup_lon": pickup_lon,
        "pickup_lat": pickup_lat,
        "dropoff_lon": dropoff_lon,
        "dropoff_lat": dropoff_lat,
        "passengers": passengers,
    }


def build_feature_row(details, feature_columns):
    distance_km = haversine_km(
        details["pickup_lon"], details["pickup_lat"],
        details["dropoff_lon"], details["dropoff_lat"],
    )

    row = {
        "distance_km": distance_km,
        "no_of_passenger": details["passengers"],
        "pickup_hour": details["pickup_dt"].hour,
        "pickup_month": details["pickup_dt"].month,
        "pickup_year": details["pickup_dt"].year,
    }

    # One-hot encode weekday exactly as in training (Friday was the dropped baseline category).
    wday = details["pickup_dt"].day_name()
    for col in feature_columns:
        if col.startswith("pickup_wday_"):
            row[col] = 1 if col == f"pickup_wday_{wday}" else 0

    return pd.DataFrame([row])[feature_columns], distance_km


def main():
    with open(FEATURE_COLUMNS_PATH) as f:
        feature_columns = json.load(f)

    model = XGBRegressor()
    model.load_model(MODEL_PATH)

    print("=== Taxifare Predictive System ===\n", flush=True)

    while True:
        details = collect_trip_details()
        X, distance_km = build_feature_row(details, feature_columns)

        predicted_fare = model.predict(X)[0]
        if not DATA_YEARS[0] <= details["pickup_dt"].year <= DATA_YEARS[1]:
            print(f"Note: the model only knows fares from {DATA_YEARS[0]} to {DATA_YEARS[1]}.")

        print(f"\nTrip distance: {distance_km:.2f} km", flush=True)
        print(f"Predicted fare: ${predicted_fare:.2f}\n", flush=True)

        again = input("Predict another trip? (y/n): ").strip().lower()
        if again != "y":
            break

    print("Done.")


if __name__ == "__main__":
    main()
