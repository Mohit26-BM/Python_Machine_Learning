# SMS Spam Detection

Recognising spam text messages from their words.

## Result

A linear SVM over words, word pairs and groups of 3 to 5 letters, tested once on 1,032 messages it never saw:

- **90% of spam caught**
- **97% of flagged messages really spam**

Cross-validation on the training data (5 folds, 5 repeats):

| Method | Spam caught | Flags that are right |
| --- | --- | --- |
| Rule: 5+ digits in a row, "£" or a link | 84% | 98% |
| Naive Bayes | 69% | 100% |
| Linear SVM, stop words removed | 87% | 98% |
| **Linear SVM, words and letter groups** | **94%** | **99%** |

A one-line rule beats Naive Bayes and is not far behind the SVM.

## Data

`mail_data.csv`: 5,572 **SMS** messages, of which 415 are exact repeats and are removed. 641 of the remaining 5,157 are spam.

## Limits

- It misses modern scams such as "your account has been suspended", because the data has none.
- Old SMS only; results say nothing about email.
- Only the text is used, with no sender or link checks.

## Run it

With Python 3.12, from this folder: `pip install -r requirements.txt`, then run `Spam_Detection.ipynb`. The notebook ends with what the first version got wrong.
