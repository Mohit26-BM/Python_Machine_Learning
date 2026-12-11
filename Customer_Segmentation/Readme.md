# Mall Customer Segmentation

Grouping 200 mall customers by income and spending with K-means.

## Five segments

| Segment | Customers | Income (k$) | Spending score | Average age |
| --- | --- | --- | --- | --- |
| Middle income, middle spending | 81 | 55 | 50 | 43 |
| High income, high spending | 39 | 87 | 82 | 33 |
| High income, low spending | 35 | 88 | 17 | 41 |
| Low income, low spending | 23 | 26 | 21 | 45 |
| Low income, high spending | 22 | 26 | 79 | 25 |

Spending does not rise with income, and the low-income high spenders are much younger than the others at that income.

## Why five

The silhouette score is highest at five (0.55), the elbow chart flattens there, and hierarchical clustering finds almost the same groups.

## Limits

- One small sample from an unnamed mall.
- "Spending score" is given by the mall and not defined.
- No revenue or offer data, so it cannot say which group earns most or responds to discounts.

## Run it

With Python 3.12, from this folder: `pip install -r requirements.txt`, then run `Customer_Segmentation.ipynb`. It ends with what the first version got wrong.
