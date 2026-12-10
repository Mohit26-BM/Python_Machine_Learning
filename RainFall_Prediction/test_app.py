"""Run with:  python -m pytest"""

import pytest

import app as rain_app
from train import load_data, make_model

WET = {"pressure": 1008, "dewpoint": 22, "humidity": 95, "cloud": 90,
       "sunshine": 0, "winddirection": 40, "windspeed": 30}
DRY = {"pressure": 1022, "dewpoint": 8, "humidity": 55, "cloud": 15,
       "sunshine": 10, "winddirection": 200, "windspeed": 10}


class FakeDatabase:
    """Stands in for Supabase so tests never touch a real database."""

    def __init__(self, fail=False):
        self.fail, self.inserted = fail, []

    def table(self, name):
        return self

    def insert(self, row):
        self.inserted.append(row)
        return self

    def execute(self):
        if self.fail:
            raise RuntimeError("database down")
        return self


@pytest.fixture
def database(monkeypatch):
    fake = FakeDatabase()
    monkeypatch.setattr(rain_app, "supabase", fake)
    return fake


@pytest.fixture
def client(database):
    return rain_app.app.test_client()


def as_form(readings):
    return {key: str(value) for key, value in readings.items()}


def test_wet_and_dry_days(client):
    assert client.post("/api/predict", json=WET).get_json()["prediction"] == "Rainfall Expected"
    assert client.post("/api/predict", json=DRY).get_json()["prediction"] == "No Rainfall Expected"


def test_form_saves_the_prediction(client, database):
    assert client.post("/result", data=as_form(WET)).status_code == 200
    assert database.inserted[0]["prediction"] == "Rainfall Expected"
    assert database.inserted[0]["humidity"] == 95


def test_simulator_saves_nothing(client, database):
    client.post("/api/predict", json=WET)
    assert database.inserted == []


@pytest.mark.parametrize(
    "field, value, label",
    [
        ("humidity", 5000, "Humidity"),
        ("pressure", -1, "Pressure"),
        ("cloud", "nan", "Cloud cover"),
        ("sunshine", "abc", "Sunshine"),
        ("windspeed", True, "Wind speed"),
        ("dewpoint", None, "Dew point"),
    ],
)
def test_bad_input_is_rejected(client, database, field, value, label):
    response = client.post("/api/predict", json={**WET, field: value})
    assert response.status_code == 400 and label in response.get_json()["error"]
    assert database.inserted == []


def test_bad_form_shows_a_message(client, database):
    response = client.post("/result", data={**as_form(WET), "humidity": "5000"})
    assert response.status_code == 400 and b"Humidity must be" in response.data
    assert client.post("/api/predict", data="hello").status_code == 400
    assert database.inserted == []


@pytest.mark.parametrize("storage", [None, FakeDatabase(fail=True)])
def test_prediction_survives_without_a_database(monkeypatch, storage):
    monkeypatch.setattr(rain_app, "supabase", storage)
    client = rain_app.app.test_client()
    response = client.post("/result", data=as_form(WET))
    assert response.status_code == 200 and b"Rainfall Expected" in response.data
    for path in ["/", "/predict", "/whatif"]:
        assert client.get(path).status_code == 200


def test_saved_model_matches_the_data():
    """Guards against a stale model file."""
    X, y = load_data()
    expected = make_model().fit(X, y).predict_proba(X)
    assert rain_app.model.predict_proba(X) == pytest.approx(expected, abs=1e-6)
