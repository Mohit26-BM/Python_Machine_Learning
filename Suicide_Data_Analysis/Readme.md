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
| Average of 2008-2010, no model | 17.43 | **4.01** | 0.932 |
| Random Forest | **17.18** | 4.32 | **0.934** |
| XGBoost (Poisson) | 25.98 | 7.03 | 0.848 |
| Poisson GLM | 36.80 | 9.14 | 0.695 |

**The best model is no better than a simple three-year average in any way that matters.** Random Forest is very slightly ahead on RMSE and R² and behind on average error. Counts change slowly, so the recent past is already a good guide.

**Clusters.** The states split into 29 and 6. In the group of six (Arunachal Pradesh, Daman & Diu, Manipur, Meghalaya, Mizoram, Nagaland), "cause not known" is about 31 percentage points higher than the average. This shows a difference in how cases were recorded, not necessarily in why people died.

## Limits

- Police records are incomplete and uneven between states.
- West Bengal's cause and profession records for 2012 are missing and appear in the file as zeros. The modelling removes those rows, and counts of deaths use the means-of-death rows, which are complete.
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
