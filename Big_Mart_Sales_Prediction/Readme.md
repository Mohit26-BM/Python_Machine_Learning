# BigMart Sales Estimate

How much will a product sell at a given outlet? A small Flask app over a one-line formula:

**estimated sales = item price × a number for the outlet**

## Result

5-fold cross-validation on 8,523 records (1,559 products, 10 outlets):

| Method | R² | Typical error (MAE) |
| --- | --- | --- |
| **Price × one number per outlet** | **0.605** | **₹750** |
| XGBoost, tuned, all 10 columns | 0.600 | ₹757 |
| Random Forest, all 10 columns | 0.596 | ₹758 |
| XGBoost, default settings | 0.523 | ₹825 |

The formula is as accurate as the larger models, can be explained in one sentence and needs no machine learning libraries to run. Price and outlet carry the information; the product's weight, type, fat content and visibility add nothing measurable.

The [notebook](Big_Mart_Sales_Prediction.ipynb) shows how this was found, and what the first version got wrong.

## Limits

- Estimates are rough: sales vary widely at the same price and outlet.
- It covers only these 10 outlets and prices within the data's range (about ₹31 to ₹267).
- One snapshot of one chain.

## Run it

From this folder, with Python 3.12:

```bash
pip install -r requirements-dev.txt
python train.py          # rebuilds model.json
python -m pytest         # tests
python app.py            # http://localhost:5000
```

For deployment, `pip install -r requirements.txt` and `gunicorn app:app`. No database or environment variables are needed.
