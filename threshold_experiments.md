# Threshold Experiments

## Validation Setup

- Dataset: `train.jsonl`
- Validation split: 80% training / 20% validation
- Random state: 42
- Stratification: intent
- Model: TF-IDF + Logistic Regression
- Number of intent classes: 77

## Overall Validation Results

- Intent accuracy: 81.10%
- Category accuracy: 91.52%

## Threshold Comparison

| Threshold | Coverage | Accepted Intent Accuracy | Accepted Category Accuracy | Human Review |
|---|---:|---:|---:|---:|
| 0.10 | 77.40% | 90.03% | 96.68% | 22.60% |
| 0.15 | 66.14% | 92.83% | 97.45% | 33.86% |
| 0.20 | 57.18% | 94.51% | 98.03% | 42.82% |
| 0.25 | 48.49% | 95.69% | 98.42% | 51.51% |
| 0.30 | 42.02% | 96.65% | 98.66% | 57.98% |
| 0.35 | 35.26% | 97.61% | 98.86% | 64.74% |
| 0.40 | 30.36% | 97.88% | 99.07% | 69.64% |

## Fraud Safety Evaluation

There were 198 actual fraud complaints in the validation set.

| Threshold | Correctly Detected and Accepted | Sent to Review | Incorrectly Accepted |
|---|---:|---:|---:|
| 0.10 | 134 | 57 | 7 |
| 0.15 | 116 | 77 | 5 |
| 0.20 | 103 | 92 | 3 |
| 0.25 | 83 | 112 | 3 |
| 0.30 | 74 | 122 | 2 |
| 0.35 | 61 | 135 | 2 |
| 0.40 | 54 | 142 | 2 |

## Decision

A confidence threshold of 0.20 is selected provisionally because it provides a balance between automatic coverage and prediction accuracy.

However, confidence thresholding alone does not guarantee fraud safety. Additional fraud-related safeguards should be considered during pipeline integration.

The final threshold and fraud-handling behavior should be validated through the complete pipeline.