# Taxi Fare Prediction

Estimates the fare of a New York taxi trip from where it starts and ends, when it starts and how many people ride. A learning project.

## Result

On 9,636 trips the models never saw:

| Model | RMSE ($) | MAE ($) | R² |
| --- | --- | --- | --- |
| Linear Regression | 4.30 | 2.22 | 0.784 |
| Random Forest | 4.17 | 2.17 | 0.797 |
| **XGBoost (used)** | **3.94** | **2.01** | **0.819** |

On average the XGBoost estimate is about $2 away from the real fare. Distance is by far the strongest input. The order is the same across five different splits of the data (XGBoost RMSE 3.98, Random Forest 4.11, Linear Regression 4.32), though the gaps are small.

## Method

- Data: `TaxiFare.csv`, 50,000 trips. Rows with a zero or negative fare, no passengers or more than six, coordinates outside New York, or zero distance are removed.
- Inputs: straight-line distance, passengers, and the hour, weekday, month and year of pickup.
- Timestamps in the data are UTC and are converted to New York time.
- XGBoost decides when to stop training using a validation set taken from the training rows, not the test rows.

## Limits

- Straight-line distance is not the route driven, and there is no traffic, toll or airport flat-rate information.
- The data covers 2009 to 2015; fares have changed since. The model cannot extrapolate to other years.
- Flat airport fares show up in the data, but the model is not told which trips they are.
- Some trips of under 50 metres have large fares, probably because of location errors. They are kept.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python predictive_system.py   # asks for a trip and estimates the fare
python -m pytest              # checks the saved model
```

`taxi_fare_prediction.ipynb` rebuilds the model.
