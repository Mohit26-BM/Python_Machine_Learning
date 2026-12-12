# H1N1 Vaccine Uptake Prediction

Estimates whether a survey respondent got the H1N1 (2009 pandemic) vaccine from their attitudes, behaviour, doctor's advice and background. Includes a small Flask web app. A learning project, not medical advice.

## Result

On 5,342 respondents the models never saw. About 21% were vaccinated, so answering "no" for everyone is already 79% accurate.

| Model | Accuracy | Precision | Recall | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- |
| **XGBoost (used)** | 0.832 | 0.648 | 0.460 | 0.538 | **0.827** |
| Logistic Regression | 0.836 | 0.683 | 0.424 | 0.523 | 0.823 |
| Random Forest | 0.836 | 0.687 | 0.419 | 0.521 | 0.818 |
| SVM | 0.838 | 0.691 | 0.430 | 0.530 | 0.805 |
| Decision Tree | 0.822 | 0.620 | 0.418 | 0.499 | 0.797 |
| Naive Bayes | 0.756 | 0.447 | 0.627 | 0.522 | 0.774 |
| KNN | 0.823 | 0.683 | 0.316 | 0.432 | 0.772 |

The best models are close: Logistic Regression is nearly as good as XGBoost.

**Threshold.** At the usual 0.5 cut-off XGBoost finds 46% of vaccinated respondents. The web app uses **0.25**, chosen by cross-validation on the training rows. On the test rows it finds 68%, with precision falling to 53% (F1 0.594).

## Method

- Data: `h1n1_vaccine_prediction.csv`, 26,707 responses, 32 inputs.
- Rows are split 80/20 first. Missing values are then filled using the training rows only (health insurance is missing for 46%).
- Categories are one-hot encoded and the inputs scaled.

## Limits

- Survey answers from one country and one pandemic; they say little about other vaccines or places.
- Inputs include race, sex and income. A real system would need a fairness review before using them.
- The percentage is the model's score and has not been checked for calibration.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python webapp/app.py      # http://127.0.0.1:5000
python -m pytest
```

`vaccine_prediction.ipynb` rebuilds the model files.
