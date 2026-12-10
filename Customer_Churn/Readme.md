# Customer Churn Prediction

Which telecom customers are likely to leave? A model behind a small Flask app, with predictions stored in Supabase.

**Live demo:** [Customer Churn Prediction](https://customer-churn-prediction-x9i2.onrender.com/)

## Result

Shallow XGBoost, measured on 1,409 customers the model never saw, with a decision threshold of 0.33:

| Metric | Model | Always "No Churn" |
|---|---|---|
| Churners caught (recall) | **75%** | 0% |
| Churn warnings that are right (precision) | 56% | none given |
| F1 | 0.64 | 0.00 |
| PR-AUC | 0.66 | 0.27 |
| ROC AUC | 0.85 | 0.50 |
| Accuracy | 77.6% | 73.5% |

At the usual 0.50 threshold accuracy is higher (80.6%) but only 52% of churners are caught. Missing a churner costs more than a false alarm, so the lower threshold is used.

## Data

[Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn): 7,043 customers, 19 features, 26.5% churned. The 11 blank `TotalCharges` values belong to customers with zero months of tenure and are set to 0.

## Method

1. Stratified 80/20 split. The test set is used once.
2. One scikit-learn pipeline: scale the numbers, one-hot encode the categories, then the model. The app loads this same pipeline.
3. Model and threshold chosen by 5-fold cross-validation on the training set.

| Candidate | Cross-validation PR-AUC |
|---|---|
| **XGBoost, depth 3** | **0.665** |
| Logistic regression | 0.658 |

The two are very close; logistic regression would be the choice if explaining the model mattered most.

### What an earlier version got wrong

SMOTE was applied before cross-validation, so synthetic copies of validation rows leaked into training. The notebook shows the difference: F1 0.86 that way against 0.57 done correctly. The final model uses no SMOTE, because it also inflates the probabilities shown to users.

## Limits

- Almost half of churn warnings are wrong, so use them for cheap, harmless actions.
- One snapshot from one company; performance elsewhere or later is unknown.
- It predicts who is likely to leave, not what would make them stay.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python train.py          # rebuilds churn_model.joblib
python -m pytest         # tests; no database needed
python app.py            # http://localhost:5000
```

To save predictions, set `SUPABASE_URL` and `SUPABASE_KEY` (see `.env.example`; the app reads environment variables, it does not load a `.env` file). Without them the app still predicts, and History and Summary stay empty.

For deployment, `pip install -r requirements.txt` and `gunicorn app:app`.

## API

`POST /predict` with all 19 fields as JSON returns:

```json
{"prediction": "Churn", "churn_probability": 71.4, "risk_level": "High"}
```

Unknown categories, out-of-range numbers, missing fields and contradictions (such as multiple lines without phone service) return 400 with an `error` message.

| Risk level | Probability |
|---|---|
| Low | below 33% |
| Medium | 33% to 60% |
| High | 60% to 80% |
| Critical | 80% and above |

## Files

| File | Purpose |
|---|---|
| `Churn_ML.ipynb` | Exploration and the reasoning behind the choices |
| `schema.py` | Input fields and allowed values |
| `train.py` | Builds `churn_model.joblib` |
| `app.py`, `templates/`, `static/` | Web app |
| `test_app.py` | Tests |
