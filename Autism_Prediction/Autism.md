# Autism Screening Answers

Can ten yes/no screening answers flag people who should be assessed for autism spectrum disorder (ASD)?

> **A learning exercise, not a diagnostic or screening tool.** The data is a small public dataset of unclear origin.

## Result: counting the answers is enough

800 people, 161 with ASD.

| Method | ASD cases flagged | Flags that are right | ROC AUC |
| --- | --- | --- | --- |
| **6 or more "yes" answers** | **94%** | 47% | 0.91 |
| 7 or more | 88% | 51% | 0.91 |
| 8 or more | 83% | 57% | 0.91 |
| Logistic regression | 88% | 53% | 0.91 |
| Random forest | 85% | 57% | 0.91 |

Models use the ten answers and age, scored by 5-fold cross-validation repeated 10 times. They rank people no better than the count.

## It does not work equally for everyone

With the cut-off at 6:

| Group (as recorded) | People | ASD cases flagged | False alarms |
| --- | --- | --- | --- |
| White-European | 257 | 98% | 62% |
| All other recorded groups | 340 | 85% | 19% |
| Not recorded | 203 | 86% (7 cases) | 15% |

47% of White-European records are ASD-positive against 6-19% in other groups, which reflects how the sample was collected, not real prevalence. Ethnicity and country are therefore not used as inputs. The smaller groups have few cases, so their figures are rough.

## Limits

- Self-reported answers; no clinical confirmation is documented.
- The cut-offs were compared on the same data they are reported on.
- A real tool would need properly collected data and validation for each group.

## Run it

With Python 3.12, from this folder: `pip install -r requirements.txt`, then run `autism.ipynb`. The notebook ends with what the first version got wrong.
