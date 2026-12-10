# Credit Card Fraud Detection

Flagging fraudulent card transactions when only 1 in 600 is fraud.

## Result

XGBoost, tested once on 56,746 transactions it never saw, 95 of them fraud:

| Frauds caught | False alarms | Precision | Recall | PR-AUC |
| --- | --- | --- | --- | --- |
| 72 of 95 | 4 | 95% | 76% | 0.83 |

## The lesson: balance the training data if you like, never the test data

A random forest trained on an equal number of fraud and genuine transactions, then scored two ways:

| Test set | Frauds caught | False alarms | Precision |
| --- | --- | --- | --- |
| Balanced (half fraud) | 83 of 95 | 3 | 97% |
| Real (0.17% fraud) | 83 of 95 | 997 | **8%** |

An earlier version of this project reported only the first kind of score.

## Method

1. Remove 1,081 duplicate rows, then split 80/20, stratified.
2. Compare models by 5-fold cross-validation on the training set, with no resampling.

   | Model | Cross-validation PR-AUC |
   | --- | --- |
   | XGBoost | 0.841 |
   | Random forest | 0.839 |
   | Logistic regression | 0.752 |

3. Choose the threshold (0.43, best F1) from the same cross-validation.
4. Test once.

XGBoost and the random forest are effectively tied.

## Choosing between the two approaches

The undersampled forest catches more frauds (83 against 72) but raises 997 false alarms instead of 4. Which is better depends on what a missed fraud costs compared with blocking a genuine card. Lowering the threshold of the final model also catches more frauds; the notebook shows the trade-off.

## Limits

- Two days of data from September 2013; fraud patterns change.
- Random split. A split by time would be closer to real use and has not been tried.
- Features are anonymised, so individual predictions cannot be explained.

## Run it

With Python 3.12:

1. Download [creditcard.csv](https://drive.google.com/file/d/1N-ReBFzEEasS9wrGl0PjPKZQuQUGSKFD/view?usp=drive_link) (about 150 MB, not in the repository) into this folder.
2. `pip install -r requirements.txt`
3. Open `Credit_Card_Fraud_with_Unbalanced_Data.ipynb` and run all cells. It takes a few minutes.
