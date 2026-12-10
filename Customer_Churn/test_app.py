"""Run with:  python -m pytest"""

import pytest

import app as churn_app
from train import evaluate, split_data

CUSTOMER = {
    "gender": "Female", "SeniorCitizen": 0, "Partner": "Yes", "Dependents": "No",
    "tenure": 1, "PhoneService": "No", "MultipleLines": "No phone service",
    "InternetService": "DSL", "OnlineSecurity": "No", "OnlineBackup": "Yes",
    "DeviceProtection": "No", "TechSupport": "No", "StreamingTV": "No",
    "StreamingMovies": "No", "Contract": "Month-to-month", "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check", "MonthlyCharges": 29.85, "TotalCharges": 29.85,
}


class FakeDatabase:
    """Stands in for Supabase so tests never touch a real database."""

    def __init__(self, rows=None, fail=False):
        self.rows, self.fail, self.inserted = rows or [], fail, []
        self._slice = slice(None)

    def table(self, name):
        self._slice = slice(None)
        return self

    def select(self, *args):
        return self

    def order(self, *args, **kwargs):
        return self

    def limit(self, count):
        self._slice = slice(0, count)
        return self

    def range(self, start, end):
        self._slice = slice(start, end + 1)
        return self

    def insert(self, row):
        self.inserted.append(row)
        return self

    def execute(self):
        if self.fail:
            raise RuntimeError("database down")
        self.data = self.rows[self._slice]
        return self


@pytest.fixture
def database(monkeypatch):
    fake = FakeDatabase()
    monkeypatch.setattr(churn_app, "supabase", fake)
    return fake


@pytest.fixture
def client(database):
    return churn_app.app.test_client()


def test_valid_customer_is_scored_and_saved(client, database):
    response = client.post("/predict", json=CUSTOMER)
    assert response.status_code == 200
    body = response.get_json()
    assert 0 <= body["churn_probability"] <= 100
    assert (body["prediction"] == "Churn") == (body["risk_level"] != "Low")
    assert database.inserted[0]["senior_citizen"] == 0
    assert database.inserted[0]["prediction"] == body["prediction"]


@pytest.mark.parametrize(
    "change, field",
    [
        ({"Contract": "banana"}, "Contract"),
        ({"tenure": -500}, "tenure"),
        ({"tenure": 1.5}, "tenure"),
        ({"tenure": "12"}, "tenure"),
        ({"MonthlyCharges": None}, "MonthlyCharges"),
        ({"TotalCharges": float("inf")}, "TotalCharges"),
        ({"SeniorCitizen": True}, "SeniorCitizen"),
        ({"MultipleLines": "Yes"}, "MultipleLines"),
        ({"InternetService": "No"}, "OnlineSecurity"),
    ],
)
def test_bad_input_is_rejected(client, database, change, field):
    response = client.post("/predict", json={**CUSTOMER, **change})
    assert response.status_code == 400
    assert field in response.get_json()["error"]
    assert database.inserted == []


def test_missing_field_and_non_json(client):
    incomplete = {key: value for key, value in CUSTOMER.items() if key != "tenure"}
    response = client.post("/predict", json=incomplete)
    assert response.status_code == 400 and "tenure" in response.get_json()["error"]
    assert client.post("/predict", data="hello").status_code == 400
    assert client.post("/predict", json=[1, 2]).status_code == 400


def test_prediction_survives_a_database_failure(client, database):
    database.fail = True
    assert client.post("/predict", json=CUSTOMER).status_code == 200
    assert client.get("/history").status_code == 200
    assert client.get("/dashboard").status_code == 200


def test_pages_work_without_a_database(monkeypatch):
    monkeypatch.setattr(churn_app, "supabase", None)
    client = churn_app.app.test_client()
    for path in ["/", "/history", "/dashboard"]:
        assert client.get(path).status_code == 200
    assert client.post("/predict", json=CUSTOMER).status_code == 200


def test_dashboard_counts_more_than_one_page(client, database):
    database.rows = [{"churn_probability": 70.0, "risk_level": "High"}] * 1500
    assert b"<h3>1500</h3>" in client.get("/dashboard").data


def test_saved_model_still_performs():
    """Guards against a stale model file or a library upgrade changing results."""
    _, X_test, _, y_test = split_data()
    bundle = churn_app.bundle
    probabilities = bundle["pipeline"].predict_proba(X_test)[:, 1]
    metrics = evaluate(y_test, probabilities, bundle["threshold"])
    assert metrics == pytest.approx(bundle["metrics"])
    assert metrics["recall"] > 0.70 and metrics["pr_auc"] > 0.63
