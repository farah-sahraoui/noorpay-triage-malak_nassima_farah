
# NoorPay — Model Evaluation Report

## 1. Evaluation setup

- **Model:** TF-IDF + Logistic Regression
- **Evaluation dataset:** `data/dev.jsonl`
- **Evaluation split:** Development set
- **Number of examples:** 601
- **Number of intents:** 77
- **Number of categories:** 6
- **Languages:** English and Moroccan Darija
- **Evaluator:** Automated Python evaluation script (`evaluate.py`)

The evaluator loads the saved classifier, predicts the category for each development example, and compares predictions with the ground-truth labels.

The evaluation script calculates accuracy, macro precision, macro recall, macro F1, weighted F1, per-category metrics, language-specific metrics, fraud recall, and a confusion matrix.

## 2. Overall results

| Metric | Result |
|---|---:|
| Category accuracy | 87.85% |
| Intent accuracy | 77.20% |
| Macro precision | 85.98% |
| Macro recall | 88.54% |
| Macro F1 | 87.05% |
| Weighted F1 | 87.86% |
| Fraud recall | 82.98% |

## 3. Per-category performance

| Category | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Transfer problem | 88.97% | 87.16% | 88.05% | 148 |
| Card problem | 92.94% | 88.27% | 90.54% | 179 |
| Fee dispute | 88.00% | 83.81% | 85.85% | 105 |
| Account access | 80.33% | 100.00% | 89.09% | 49 |
| Suspected fraud | 81.25% | 82.98% | 82.11% | 47 |
| Other | 84.42% | 89.04% | 86.67% | 73 |

## 4. Language-specific performance

| Metric | English | Darija |
|---|---:|---:|
| Examples | 300 | 301 |
| Accuracy | 95.33% | 80.40% |
| Precision | 95.11% | 77.62% |
| Recall | 95.97% | 80.82% |
| Macro F1 | 95.49% | 78.68% |
| Fraud recall | 91.67% | 73.91% |

The model performs better on English than on Darija. Darija is therefore an important area for future improvement.

## 5. Confusion matrix

Rows represent actual categories and columns represent predicted categories.

| Actual / Predicted | Transfer | Card | Fee | Account | Fraud | Other |
|---|---:|---:|---:|---:|---:|---:|
| Transfer | 129 | 4 | 5 | 6 | 0 | 4 |
| Card | 8 | 158 | 3 | 2 | 5 | 3 |
| Fee | 4 | 3 | 88 | 2 | 3 | 5 |
| Account | 0 | 0 | 0 | 49 | 0 | 0 |
| Fraud | 1 | 3 | 2 | 2 | 39 | 0 |
| Other | 3 | 2 | 2 | 0 | 1 | 65 |

There are 73 category-level misclassifications in the development set.

## 6. Preliminary error analysis

The confusion matrix reveals the following error distribution:

| Actual category | Misclassified examples |
|---|---:|
| Transfer problem | 19 |
| Card problem | 21 |
| Fee dispute | 17 |
| Account access | 0 |
| Suspected fraud | 8 |
| Other | 8 |
| **Total** | **73** |

The largest number of category-level errors comes from card problems, transfer problems, and fee disputes.

These categories can contain overlapping vocabulary, especially when a complaint mentions a failed payment, a card transaction, or an unexpected deduction.

The Darija results also indicate that multilingual classification requires further improvement.

### Twenty individual development-set errors

The 20 actual complaint examples, their true labels, predicted labels, and error descriptions must be extracted from the model's predictions on `data/dev.jsonl` before this section can be considered complete.

No individual examples are fabricated in this report.

## 7. Evaluator choice

The project uses a deterministic Python evaluator.

This choice is appropriate because:

- The development dataset has ground-truth labels.
- Predictions can be compared directly with those labels.
- Metrics are reproducible.
- The same evaluation can be rerun after model changes.
- The evaluator does not require an external LLM or manual subjective scoring.

## 8. Regression testing

The project includes `test_triage.py`, which checks:

1. Complaint routing.
2. Sensitive-data masking.
3. Information extraction.
4. JSONL complaint reading.
5. The complete complaint-processing pipeline.

The test suite was executed using:

`python test_triage.py`

**Observed result:** All five test groups passed.

The complete pipeline test processed seven complaints successfully.

### Security traps and real failure cases

The required regression suite must also verify:

- The original 10 security traps from `traps.jsonl`.
- Two real failures identified from development-set evaluation.

These 12 cases must be explicitly included in executable regression tests. Their coverage and results still need verification.

## 9. Conclusion

The TF-IDF + Logistic Regression classifier achieves 87.05% macro F1 and 87.85% category accuracy on the 601-example development set.

English performance is stronger than Darija performance. Fraud recall is 82.98%, which makes fraud-related errors an important area for continued attention.

The project has a reproducible evaluation script and a passing basic pipeline test suite. Individual error analysis and the complete 12-case regression suite remain to be finalized.
