# Which Publisher Does This Sound Like?

This began as a fake news detector scoring 98%. **It was recognising publishers, not falsehoods.**

## What a high score hid

83% of the "reliable" articles come from two publishers, The New York Times and Breitbart. Hide one during training, strip its name from the text, and its articles are often called unreliable:

| Publisher not seen in training | Its articles wrongly called unreliable |
| --- | --- |
| The New York Times (6,224) | **61%** |
| Breitbart (2,348) | **32%** |

On an ordinary random split the same model scores 95.5%. Using only each author's usual label, without reading any text, scores 93.3%.

The model picks up house style. "The city council approved the new budget on Tuesday" scores 0.45 unreliable; "Mr. Smith said on Tuesday that the council approved the new budget" scores 0.01.

## What it can claim

Only that a text **resembles the unreliable articles in this dataset**. It cannot check whether anything is true.

## Method

Repeated and blank articles removed; author not used; publisher names removed; TF-IDF fitted on training articles only; logistic regression.

## Run it

With Python 3.12, from this folder:

1. Download [train.csv](https://drive.google.com/file/d/1xLoxRDeXiqnwg8nrrCP_iBsUtbP6ulI4/view?usp=sharing) (about 99 MB, not in the repository) into this folder.
2. `pip install -r requirements.txt`
3. Run `Fake_News_Detection.ipynb`. It ends with what the first version got wrong.
