# H1N1 Vaccine Uptake Prediction

Estimates whether a survey respondent got the H1N1 (2009 pandemic) vaccine from their attitudes, behaviour, doctor's advice and background. Includes a small Flask web app. A learning project, not medical advice.

## Result

About 21% of respondents were vaccinated, so answering "no" for everyone is already 79% accurate. Models are chosen by 5-fold cross-validation on the training rows; the other columns are from 5,342 test respondents.

| Model | ROC AUC (cross-validation) | ROC AUC (test) | Accuracy | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- |
| **XGBoost (used)** | **0.867** | **0.860** | 0.849 | 0.710 | 0.488 | 0.579 |
| Logistic Regression | 0.859 | 0.850 | 0.849 | 0.715 | 0.480 | 0.575 |
| Random Forest | 0.856 | 0.850 | 0.850 | 0.749 | 0.445 | 0.558 |
| Decision Tree | 0.826 | 0.828 | 0.831 | 0.645 | 0.459 | 0.536 |
| KNN | 0.802 | 0.800 | 0.829 | 0.702 | 0.342 | 0.460 |
| Naive Bayes | 0.788 | 0.778 | 0.711 | 0.400 | 0.725 | 0.516 |

XGBoost leads, but Logistic Regression is close behind.

**Threshold.** At the usual 0.5 cut-off the model finds 49% of vaccinated respondents. The web app uses **0.30**, chosen by cross-validation on the training rows. On the test rows it finds 68%, with precision falling from 71% to 57% (F1 0.620). Cut-offs from 0.25 to 0.35 give almost the same F1.

**The percentage is close to reality.** Among test respondents scored 50-75%, 58% were vaccinated (average score 62%); in the other score bands the two differ by a point at most.

**For the web app.** It asks every question. On the 2,363 test respondents who answered every question, ROC AUC is 0.862.

## Method

- Data: `h1n1_vaccine_prediction.csv`, 26,707 responses, 32 inputs, split 80/20 before anything else.
- **Unanswered questions are recorded.** 46% gave no health insurance answer, and 11% of them were vaccinated, against 32% of those who said they were insured. A `_missing` column marks such gaps before they are filled, using the training rows only.
- XGBoost's depth and learning rate are chosen by cross-validation on the training rows.

## Limits

- Part of the model's skill comes from which questions people skipped. That tells us about the survey, not about health, and the web app cannot use it.
- Opinions and behaviour were collected after the vaccine was on offer, so they may be results of getting vaccinated as much as reasons for it.
- One country and one pandemic.
- Inputs include race, sex and income. A real system would need a fairness review before using them.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python webapp/app.py      # http://127.0.0.1:5000
python -m pytest
```

`vaccine_prediction.ipynb` rebuilds the model files.
