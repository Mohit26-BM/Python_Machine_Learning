"""Run with:  python -m pytest"""

import json

import pytest

import app as insurance_app
from train import MODEL_FILE, train

client = insurance_app.app.test_client()
PERSON = {"age": "40", "bmi": "32", "children": "2", "smoker": "yes"}


def estimate(**change):
    return sum(amount for _, amount in insurance_app.breakdown(insurance_app.read_form({**PERSON, **change})))


def test_estimate_follows_the_formula():
    model = insurance_app.MODEL
    w = model["weights"]
    expected = model["base"] + w["age_squared"] * 1600 + w["children"] * 2 + w["smoker"] + w["obese_smoker"]
    assert estimate() == pytest.approx(expected)
    response = client.get("/", query_string=PERSON)
    assert response.status_code == 200 and f"${expected:,.0f}" in response.get_data(as_text=True)


def test_obesity_extra_applies_to_smokers_only():
    assert estimate(bmi="30") - estimate(bmi="29.9") == pytest.approx(insurance_app.MODEL["weights"]["obese_smoker"])
    assert estimate(smoker="no", bmi="40") == pytest.approx(estimate(smoker="no", bmi="20"))


@pytest.mark.parametrize(
    "field, value",
    [("age", "-5"), ("age", "30.5"), ("age", "100"), ("bmi", "nan"), ("bmi", ""),
     ("children", "-1"), ("children", "abc"), ("smoker", "banana")],
)
def test_bad_input_is_rejected(field, value):
    response = client.get("/", query_string={**PERSON, field: value})
    assert response.status_code == 400 and b"Estimated yearly charges</p>" not in response.data


def test_empty_page_and_escaping():
    assert client.get("/").status_code == 200
    response = client.get("/", query_string={**PERSON, "age": '"><script>x()</script>'})
    assert b"<script>x()" not in response.data


def test_saved_model_matches_the_data():
    saved = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
    fresh = train()
    assert saved["base"] == pytest.approx(fresh["base"], abs=0.01)
    assert saved["weights"] == pytest.approx(fresh["weights"], abs=0.001)
    assert saved["scores"] == pytest.approx(fresh["scores"])
    assert saved["scores"]["r2"] > 0.85
