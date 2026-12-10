# RainCast: was it a rainy day?

A Flask app that estimates, from one day's weather readings, whether that day was rainy.

**Live demo:** [RainCast](https://raincast-rainfall-predictor.onrender.com)

**It is not a forecast.** Cloud cover and sunshine are measured over the day itself.

## Result

366 days, 249 of them rainy. Averages over the same 100 test folds (5-fold cross-validation, repeated 20 times):

| Method | Accuracy | Rainy days caught | Dry days caught | ROC AUC |
| --- | --- | --- | --- | --- |
| Always rain | 68% | 100% | 0% | 0.50 |
| One split on cloud cover | 79% | 82% | 71% | 0.77 |
| **Logistic Regression (used)** | 78% | 80% | **74%** | 0.87 |
| Random Forest | 80% | 87% | 64% | 0.86 |
| XGBoost | 77% | 85% | 61% | 0.82 |
| Decision Tree | 74% | 80% | 59% | 0.70 |

The methods are close, and one cut on cloud cover is nearly as accurate as any of them. Logistic Regression is used because it ranks days as well as the forest, catches more dry days and can be explained. Its classes are weighted equally, so the app calls the output a rain score, not a probability.

## Can it forecast tomorrow?

Barely. From today's readings, tested in date order: 73% for a Random Forest, 70% for "same as today", 68% for "always rain".

## Method

One pipeline: fill gaps, scale, Logistic Regression, using pressure, dew point, humidity, cloud cover, sunshine, wind direction and wind speed. The temperature columns are dropped because they move with dew point. The notebook ends with what the first version got wrong.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python train.py          # rebuilds rainfall_model.joblib
python -m pytest         # tests; no database needed
python app.py            # http://localhost:5000
```

For deployment, `pip install -r requirements.txt` and `gunicorn app:app`.

## Saving predictions

Optional. Set `SUPABASE_URL` and `SUPABASE_KEY` as environment variables (see `.env.example`).

**Use the anon key, never the service-role key**, which bypasses all access rules. The app only inserts, so allow just that:

```sql
alter table rain_predictions enable row level security;
create policy "anon can insert" on rain_predictions for insert to anon with check (true);
```

## Pages

| Route | What it does |
| --- | --- |
| `/` | Results and what the model weighs |
| `/predict` | Enter one day's readings |
| `/whatif` | Move sliders and watch the score; nothing is saved |
