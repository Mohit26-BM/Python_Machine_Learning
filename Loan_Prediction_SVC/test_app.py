"""Run with:  python -m pytest"""

import pytest

import app as loan_app
from train import cross_check, load_data, make_model

APPLICATION = {
    "married": "Yes", "dependents": "0", "education": "Graduate", "self_employed": "No",
    "applicant_income": "5000", "coapplicant_income": "0", "loan_amount": "128",
    "loan_term": "360", "credit_history": "1", "property_area": "Urban",
}


class FakeDatabase:
    """Stands in for Supabase so tests never touch a real database."""

    def __init__(self, fail=False):
        self.fail, self.inserted, self.data = fail, [], []

    def __getattr__(self, name):  # table, select, order, limit
        return lambda *args, **kwargs: self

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
    monkeypatch.setattr(loan_app, "supabase", fake)
    return fake


@pytest.fixture
def client(database):
    return loan_app.app.test_client()


def test_valid_application_is_scored_and_saved(client, database):
    response = client.post("/predict", json={**APPLICATION, "dependents": "3+"})
    assert response.status_code == 200
    assert response.get_json()["prediction"] == "Approved"
    saved = database.inserted[0]
    assert saved["dependents"] == 4 and "gender" not in saved


def test_bad_credit_history_is_rejected(client):
    response = client.post("/predict", json={**APPLICATION, "credit_history": "0"})
    assert response.get_json()["prediction"] == "Rejected"


@pytest.mark.parametrize(
    "field, value",
    [
        ("married", "banana"),
        ("coapplicant_income", -99999999),
        ("credit_history", 50),
        ("credit_history", 0.5),
        ("applicant_income", "nan"),
        ("applicant_income", "abc"),
        ("applicant_income", True),
        ("loan_amount", 1e9),
        ("loan_term", 0),
        ("dependents", None),
    ],
)
def test_bad_input_is_rejected(client, database, field, value):
    for path in ["/predict", "/api/simulate"]:
        response = client.post(path, json={**APPLICATION, field: value})
        assert response.status_code == 400
        assert field in response.get_json()["error"]
    assert database.inserted == []


def test_missing_field_and_non_json(client):
    incomplete = {key: value for key, value in APPLICATION.items() if key != "loan_term"}
    response = client.post("/predict", json=incomplete)
    assert response.status_code == 400 and "loan_term" in response.get_json()["error"]
    assert client.post("/predict", data="hello").status_code == 400


def test_simulate_saves_nothing(client, database):
    assert client.post("/api/simulate", json=APPLICATION).status_code == 200
    assert database.inserted == []


@pytest.mark.parametrize("storage", [None, FakeDatabase(fail=True)])
def test_works_without_a_database(monkeypatch, storage):
    monkeypatch.setattr(loan_app, "supabase", storage)
    client = loan_app.app.test_client()
    for path in ["/", "/predict", "/simulate", "/insights", "/dashboard"]:
        assert client.get(path).status_code == 200
    assert client.post("/predict", json=APPLICATION).status_code == 200


def test_saved_model_matches_the_data():
    """Guards against a stale model file."""
    X, y = load_data()
    fresh = make_model().fit(X, y)
    complete = X.dropna()
    saved = loan_app.model.predict_proba(complete)
    assert saved == pytest.approx(fresh.predict_proba(complete), abs=1e-6)
    assert cross_check(fresh, X, y) == pytest.approx(
        loan_app.bundle["comparison"]["Logistic Regression"], abs=1e-6
    )
