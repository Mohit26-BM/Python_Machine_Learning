# Suicides in India, 2001-2012: analysis and modelling

A study of police-recorded suicide counts from the National Crime Records Bureau. The figures are totals by state, year, category, gender and age group, not records of individuals. A learning project.

> If you or someone you know is struggling: **Tele-MANAS 14416** or **1800-89-14416** (free, 24x7, Government of India). Emergency: **112**.

## What it covers

**`suicides_eda.ipynb`: the data and its patterns**

- Why the file cannot be added up as it stands: five category groups describe the same deaths, only some have total rows, and three causes are spelled differently in 2002.
- Trend by year and by gender, age groups, leading causes (also by gender), states, and means.

**`suicides_modeling.ipynb`: two experiments**

- Predicting the recorded count for a state, cause, gender and age group in 2011-2012 from 2001-2010.
- Grouping states by the mix of causes recorded in each.

## Results

| Predicting 2011-2012 | RMSE | MAE | R² |
| --- | --- | --- | --- |
| **Average of 2008-2010, no model** | **25.08** | **4.79** | **0.857** |
| Random Forest | 25.31 | 5.14 | 0.854 |
| XGBoost (Poisson) | 30.05 | 7.74 | 0.794 |
| Poisson GLM | 40.63 | 9.93 | 0.623 |

**No model beats a simple three-year average.** Counts change slowly, so the recent past is the best guide. An earlier version reported R² 0.91 for Random Forest, from a random split that put the same state and cause in both training and test data.

**Clusters.** The states split into 29 and 6. In the group of six (Arunachal Pradesh, Daman & Diu, Manipur, Meghalaya, Mizoram, Nagaland), "cause not known" is about 31 percentage points higher than the average. This shows a difference in how cases were recorded, not necessarily in why people died.

## Limits

- Police records are incomplete and uneven between states.
- West Bengal has no cause or profession records for 2012. Counts of deaths therefore use the means-of-death rows, which are complete.
- These are counts, not rates: a larger state records more because more people live there.
- Nothing here shows cause and effect.

For an interactive view with rates per 100,000 people, see the [dashboard](https://mohit26-bm.github.io/Suicides-in-India-2001-2012-/).

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements.txt
jupyter notebook
```

Run `suicides_eda.ipynb`, then `suicides_modeling.ipynb`. Each loads the CSV itself.
