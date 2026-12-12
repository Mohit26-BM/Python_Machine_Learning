import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "webapp"))
import app as web  # noqa: E402

ANSWERS = {col: low for col, (low, _) in web.NUMERIC_RANGES.items()} | {col: allowed[0] for col, allowed in web.CATEGORIES.items()}


def post(body):
    return web.app.test_client().post("/predict", json=body)


def test_page_shows_the_saved_model_facts():
    page = web.app.test_client().get("/").get_data(as_text=True)
    assert f"{web.MODEL_INFO['rows']:,}" in page and str(web.MODEL_INFO["roc_auc_answered"]) in page


def test_doctor_recommendation_raises_the_estimate():
    without = post(ANSWERS).get_json()
    with_it = post(ANSWERS | {"dr_recc_h1n1_vacc": 1, "is_h1n1_vacc_effective": 5, "is_h1n1_risky": 5}).get_json()
    assert 0 <= without["probability"] < with_it["probability"] <= 1
    assert with_it["prediction"] is (with_it["probability"] >= web.MODEL_INFO["threshold"])


def test_bad_requests_are_refused():
    for body in [None, [], {}, ANSWERS | {"h1n1_worry": 9}, ANSWERS | {"sex": "?"}, ANSWERS | {"no_of_adults": "two"}]:
        assert post(body).status_code == 400, body


def test_debugger_is_off():
    assert not web.app.debug
