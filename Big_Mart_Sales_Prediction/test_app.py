"""Run with:  python -m pytest"""

import json

import pytest

import app as sales_app
from train import MODEL_FILE, train

client = sales_app.app.test_client()


def test_estimate_is_price_times_the_outlet_factor():
    response = client.get("/?price=100&outlet=OUT049")
    expected = 100 * sales_app.OUTLETS["OUT049"]["factor"]
    assert response.status_code == 200
    assert f"₹{expected:,.0f}" in response.get_data(as_text=True)


def test_empty_page_has_no_result():
    response = client.get("/")
    assert response.status_code == 200 and b"Estimated sales at" not in response.data


@pytest.mark.parametrize(
    "query",
    ["price=-500&outlet=OUT049", "price=nan&outlet=OUT049", "price=abc&outlet=OUT049",
     "price=&outlet=OUT049", "price=100000&outlet=OUT049", "price=100&outlet=OUT999", "price=100"],
)
def test_bad_input_is_rejected(query):
    response = client.get("/?" + query)
    assert response.status_code == 400 and b"Estimated sales at" not in response.data


def test_input_is_escaped():
    response = client.get("/", query_string={"price": '"><script>x()</script>', "outlet": "OUT049"})
    assert b"<script>x()" not in response.data


def test_saved_model_matches_the_data():
    saved = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
    fresh = train()
    assert saved["outlets"] == fresh["outlets"]
    assert saved["scores"] == pytest.approx(fresh["scores"])
    assert saved["scores"]["r2"] > 0.58
