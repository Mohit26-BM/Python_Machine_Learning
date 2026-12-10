# Loan Approval Prediction

Predicts whether a loan application would be approved, based on 614 past decisions. A learning project, not a lending tool.

**Live demo:** [LoanIQ](https://loan-approval-1-2wn7.onrender.com/)

## Result

Averages from 5-fold cross-validation repeated 20 times:

| Method | Accuracy | Rejections caught | Rejections right | ROC AUC |
| --- | --- | --- | --- | --- |
| Approve everyone | 69% | 0% | – | 0.50 |
| Rule: reject if credit history is bad | **81%** | 43% | 92% | – |
| **Logistic Regression, balanced (used)** | 76% | **54%** | 65% | 0.76 |
| Logistic Regression, unweighted | 81% | 43% | 91% | 0.76 |
| Random Forest | 79% | 46% | 77% | 0.77 |

**A single rule is as accurate as any model here.** The model used catches more of the rejected applications, and pays for it by rejecting more that were approved. Credit history carries most of the information; the other inputs add little.

## Method

- One scikit-learn pipeline: fill gaps, one-hot encode, scale, Logistic Regression. The app loads this same pipeline.
- Gender is not used. Adding it back does not change the scores meaningfully.
- One test split is unreliable on data this small (the notebook shows how much it swings), so every score is cross-validated.

The notebook ends with a section on what the first version got wrong.

## Limits

- A small teaching dataset with no stated source for the decisions.
- It copies past decisions, including any unfairness in them, and says nothing about who would repay.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python train.py          # rebuilds loan_model.joblib
python -m pytest         # tests; no database needed
python app.py            # http://localhost:5000
```

To save predictions, set `SUPABASE_URL` and `SUPABASE_KEY` (a `.env` file works; see `.env.example`). Without them the app still predicts and the dashboard stays empty.

For deployment, `pip install -r requirements.txt` and `gunicorn app:app`.

The app no longer sends `gender` to the `loan_predictions` table. If that column is `NOT NULL`, allow nulls:

```sql
alter table loan_predictions alter column gender drop not null;
```

## Pages

| Page | What it does |
| --- | --- |
| `/` | Overview and the comparison above |
| `/predict` | Application form |
| `/simulate` | Change inputs and watch the result; nothing is saved |
| `/insights` | The model's weights |
| `/dashboard` | Totals and recent saved predictions |
