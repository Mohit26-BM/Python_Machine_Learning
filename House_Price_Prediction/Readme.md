# California House Values

Estimating the median house value of a California district, from 1990 census data.

## Result

Gradient boosting, tested once on 4,128 districts it never saw:

- **R² 0.84**
- **Typical error $31,000**

Cross-validation on the training data:

| Method | R² | Typical error |
| --- | --- | --- |
| Predict the average | 0.00 | $91,000 |
| Linear regression | 0.61 | $53,000 |
| **Gradient boosting** | **0.83** | **$32,000** |

Location and income do most of the work.

## Data

[California Housing](https://scikit-learn.org/stable/datasets/real_world.html#california-housing-dataset): 20,640 districts. scikit-learn downloads it on first use.

This project first used the Boston Housing data. It was replaced because one of its columns was computed from the share of Black residents, and scikit-learn has withdrawn the dataset.

## Limits

- 1990 prices, so not usable for valuing anything today.
- Values stop at $500,000 (about 5% of districts).
- Each row is a district, not a house.
- Neighbouring districts can fall on both sides of the split, so a new area would likely score lower.

## Run it

With Python 3.12, from this folder: `pip install -r requirements.txt`, then run `Housing_Prediction.ipynb`. It ends with what the first version got wrong.
