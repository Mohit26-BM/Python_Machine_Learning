import json

from xgboost import XGBRegressor

import predictive_system as app


def fare(dropoff_lon, dropoff_lat, when="2012-06-15 17:30:00"):
    columns = json.loads(app.FEATURE_COLUMNS_PATH.read_text())
    model = XGBRegressor()
    model.load_model(app.MODEL_PATH)
    row, km = app.build_feature_row({
        "pickup_dt": app.pd.to_datetime(when), "pickup_lon": -73.985, "pickup_lat": 40.758,
        "dropoff_lon": dropoff_lon, "dropoff_lat": dropoff_lat, "passengers": 1,
    }, columns)
    assert list(row.columns) == columns
    return float(model.predict(row)[0]), km


def test_longer_trips_cost_more():
    short, short_km = fare(-73.978, 40.764)
    long, long_km = fare(-73.790, 40.645)      # to JFK airport
    assert short_km < 1.5 < 15 < long_km
    assert 2 < short < 12
    assert long > 3 * short
