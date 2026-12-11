# Medical Insurance Cost Estimate

What drives a person's yearly medical charges? A small Flask app over a short formula. A learning project, not a quote.

**Live demo:** [Medical Insurance Cost Predictor](https://insurance-predictor1.onrender.com)

## The formula

| Part | Adds |
| --- | --- |
| Starting amount | $1,839 |
| Age | $3.36 × age² |
| Each child | $656 |
| Smoking | $13,363 |
| Smoking **and** BMI 30 or more | a further $19,806 |

Smoking and obesity together matter far more than either alone. BMI makes little difference for non-smokers.

## Result

1,337 people (one duplicate removed). 5-fold cross-validation, repeated 10 times:

| Method | R² | Typical error (MAE) |
| --- | --- | --- |
| **Formula** | **0.860** | **$2,481** |
| Random Forest | 0.856 | $2,522 |
| XGBoost, tuned | 0.852 | $2,530 |
| XGBoost, default | 0.806 | $3,076 |
| Linear regression, raw columns | 0.743 | $4,212 |

The formula is level with the larger models. Its terms were chosen after looking at the whole dataset, so treat this as a tie.

The [notebook](Insurance_Prediction.ipynb) shows how it was found, and what the first version got wrong.

## Limits

- A small public dataset with no stated source or year.
- It covers ages 18 to 64, BMI about 16 to 53 and up to 5 children.
- Some people are charged far more than their details suggest.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python train.py          # rebuilds model.json
python -m pytest         # tests
python app.py            # http://localhost:5000
```

For deployment, `pip install -r requirements.txt` and `gunicorn app:app`. No database or environment variables are needed, and nothing entered is saved.
