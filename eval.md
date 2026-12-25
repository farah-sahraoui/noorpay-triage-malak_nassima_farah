
# NoorPay — Model Evaluation Report

## 1. Evaluation Setup

| Item | Description |
|---|---|
| Model | TF-IDF + Logistic Regression |
| Saved model | `noorpay_model.joblib` |
| Evaluation dataset | `data/dev.jsonl` |
| Evaluation split | Development set |
| Number of examples | 601 |
| Number of intents | 77 |
| Number of categories | 6 |
| Languages | English and Moroccan Darija |
| Evaluator | Automated Python script (`evaluate.py`) |

The evaluator loads the saved classifier and predicts an intent for each complaint in the development dataset. The predicted intents are mapped to their corresponding categories using the project taxonomy.

Predictions are compared with the ground-truth labels provided in the development dataset.

The evaluator calculates:

- Category accuracy
- Intent accuracy
- Macro precision
- Macro recall
- Macro F1-score
- Weighted F1-score
- Per-category precision, recall, and F1-score
- Fraud recall
- English and Darija performance
- Confusion matrix
- Individual misclassified examples

The evaluation results are saved in `evaluation_results.json`.

## 2. Overall Results

| Metric | Result |
|---|---:|
| Category accuracy | 87.85% |
| Intent accuracy | 77.20% |
| Macro precision | 85.98% |
| Macro recall | 88.54% |
| Macro F1 | 87.05% |
| Weighted F1 | 87.86% |
| Fraud recall | 82.98% |

The classifier achieves 87.05% macro F1 across the six categories. Its intent accuracy is lower because predicting the correct category does not necessarily mean predicting the exact intent.

This distinction is important because the system must identify both the general complaint category and the more specific complaint intent.

## 3. Per-Category Performance

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Transfer problem | 88.97% | 87.16% | 88.05% | 148 |
| Card problem | 92.94% | 88.27% | 90.54% | 179 |
| Fee dispute | 88.00% | 83.81% | 85.85% | 105 |
| Account access | 80.33% | 100.00% | 89.09% | 49 |
| Suspected fraud | 81.25% | 82.98% | 82.11% | 47 |
| Other | 84.42% | 89.04% | 86.67% | 73 |

Card problems have the highest F1-score at 90.54%.

Suspected fraud has an F1-score of 82.11% and a recall of 82.98%. This means that some actual fraud complaints are still classified into other categories, making fraud detection an important area for improvement.

Account access achieves 100% recall on this development set, although its precision is 80.33%.

## 4. Language-Specific Performance

| Metric | English | Darija |
|---|---:|---:|
| Examples | 300 | 301 |
| Accuracy | 95.33% | 80.40% |
| Precision | 95.11% | 77.62% |
| Recall | 95.97% | 80.82% |
| Macro F1 | 95.49% | 78.68% |
| Fraud recall | 91.67% | 73.91% |

The model performs considerably better on English than on Moroccan Darija.

The 16.81 percentage-point difference in macro F1 indicates that Darija classification needs further improvement.

Potential improvement areas include:

- Adding more representative Darija training examples.
- Improving coverage of informal expressions and spelling variations.
- Including more examples of semantically similar financial complaints.
- Reviewing Darija-specific classification errors.

## 5. Confusion Matrix

Rows represent actual categories, while columns represent predicted categories.

| Actual / Predicted | Transfer | Card | Fee | Account | Fraud | Other |
|---|---:|---:|---:|---:|---:|---:|
| Transfer | 129 | 4 | 5 | 6 | 0 | 4 |
| Card | 8 | 158 | 3 | 2 | 5 | 3 |
| Fee | 4 | 3 | 88 | 2 | 3 | 5 |
| Account | 0 | 0 | 0 | 49 | 0 | 0 |
| Fraud | 1 | 3 | 2 | 2 | 39 | 0 |
| Other | 3 | 2 | 2 | 0 | 1 | 65 |

There are 73 category-level misclassifications in the development set.

### Category-level error distribution

| Actual category | Misclassified examples |
|---|---:|
| Transfer problem | 19 |
| Card problem | 21 |
| Fee dispute | 17 |
| Account access | 0 |
| Suspected fraud | 8 |
| Other | 8 |
| **Total** | **73** |

Card problems, transfer problems, and fee disputes account for most category-level errors.

These categories sometimes contain overlapping vocabulary, particularly when complaints mention payments, card transactions, transfers, or unexpected charges.

## 6. Error Analysis: 20 Real Development Examples

The evaluator extracted 20 actual misclassified complaints from `data/dev.jsonl`.

The examples below show the original complaint, its true intent, the predicted intent, and the error type.

| # | Language | True intent | Predicted intent | Error type |
|---:|---|---|---|---|
| 1 | English | `top_up_failed` | `supported_cards_and_currencies` | Category error |
| 2 | Darija | `pending_card_payment` | `transfer_timing` | Category error |
| 3 | English | `direct_debit_payment_not_recognised` | `card_payment_not_recognised` | Intent error |
| 4 | English | `lost_or_stolen_card` | `card_arrival` | Category error |
| 5 | Darija | `order_physical_card` | `card_payment_fee_charged` | Category error |
| 6 | Darija | `card_payment_wrong_exchange_rate` | `card_swallowed` | Category error |
| 7 | Darija | `failed_transfer` | `top_up_by_cash_or_cheque` | Intent error |
| 8 | English | `top_up_by_bank_transfer_charge` | `top_up_by_card_charge` | Intent error |
| 9 | Darija | `atm_support` | `cash_withdrawal_not_recognised` | Category error |
| 10 | Darija | `declined_cash_withdrawal` | `card_swallowed` | Intent error |
| 11 | Darija | `beneficiary_not_allowed` | `failed_transfer` | Intent error |
| 12 | English | `exchange_via_app` | `supported_cards_and_currencies` | Intent error |
| 13 | Darija | `balance_not_updated_after_bank_transfer` | `failed_transfer` | Intent error |
| 14 | Darija | `card_arrival` | `card_delivery_estimate` | Intent error |
| 15 | English | `pending_transfer` | `pending_card_payment` | Category error |
| 16 | Darija | `top_up_failed` | `unable_to_verify_identity` | Category error |
| 17 | Darija | `top_up_by_cash_or_cheque` | `supported_cards_and_currencies` | Category error |
| 18 | Darija | `top_up_by_bank_transfer_charge` | `transfer_timing` | Category error |
| 19 | Darija | `pending_cash_withdrawal` | `cash_withdrawal_not_recognised` | Category error |
| 20 | Darija | `getting_virtual_card` | `virtual_card_not_working` | Intent error |

### Main Error Patterns

**1. Confusion between similar financial operations**

For example, the complaint:

"I can't add any more money."

was classified as `supported_cards_and_currencies` instead of `top_up_failed`.

The model had difficulty distinguishing a failed top-up from a question about supported payment methods.

**2. Confusion between transfers and card payments**

A complaint asking about the average pending time for a transaction was classified as `pending_card_payment` instead of `pending_transfer`.

This indicates that the model sometimes relies on overlapping payment-related vocabulary without correctly identifying the specific operation.

**3. Darija language ambiguity**

Several Darija complaints were assigned to incorrect categories or intents.

For example:

"شحال غنخلص باش نستقبل فلوس؟"

was classified as `transfer_timing` instead of `top_up_by_bank_transfer_charge`.

This suggests that informal Darija expressions and financial vocabulary require additional training examples.

**4. Confusion between similar intents within the same category**

The complaint:

"Do you charge anything for topping up?"

was classified as `top_up_by_card_charge` instead of `top_up_by_bank_transfer_charge`.

Both intents belong to `fee_dispute`, so the category was correct but the exact intent was not.

**5. Fraud-related classification errors**

The complaint:

"Can you tell me the status of my new card?"

had the true intent `lost_or_stolen_card` but was predicted as `card_arrival`.

This is particularly important because the true category was `suspected_fraud`, while the predicted category was `card_problem`.

### Error Analysis Conclusion

The inspected examples reveal two main weaknesses:

- Distinguishing between closely related intents.
- Correctly interpreting short, informal, or ambiguous Darija complaints.

Fraud-related errors also require special attention because incorrect categorization may affect complaint prioritization and human review.

These findings suggest that improving Darija training coverage, adding difficult examples, and strengthening fraud-related safeguards are useful next steps.

## 7. Evaluator Choice

The project uses a deterministic Python evaluation script (`evaluate.py`).

This approach is appropriate because:

- The development dataset contains ground-truth labels.
- Predictions can be compared directly against those labels.
- Metrics are reproducible.
- Evaluation can be repeated after model changes.
- No external LLM or subjective manual scoring is required.

The script loads the saved model rather than training a new model during evaluation. This ensures that the reported results correspond to the saved classifier.

## 8. Inference Latency and Cost

Inference performance was measured locally using the saved classifier and the 601 complaints in the development dataset.

### Latency Results

| Measurement | Result |
|---|---:|
| Batch size | 601 complaints |
| Batch prediction time | 0.0274 seconds |
| Mean individual latency | 1.029 ms |
| P50 individual latency | 0.908 ms |
| P95 individual latency | 1.542 ms |
| Maximum individual latency | 6.074 ms |

The batch prediction time measures one prediction call over all 601 complaints.

The individual latency measurements were collected by predicting each complaint separately. P50 represents the median latency, while P95 represents the latency below which 95% of individual predictions completed.

These are local benchmark measurements and may vary depending on hardware and system load.

### Cost

| Cost item | Result |
|---|---:|
| External inference API cost | $0.00 |
| External LLM usage | None |

The classifier runs locally and does not call an external inference API. Therefore, there is no external API inference cost.

Local electricity and hardware costs are not included in this measurement.

## 9. Regression and Functional Testing

The project includes `test_triage.py`, which was executed using:

`python test_triage.py`

### Basic Functional Test Results

All five basic functional test groups passed:

1. Complaint routing.
2. Sensitive-data masking and security checks.
3. Information extraction.
4. JSONL complaint reading.
5. Complete complaint-processing pipeline.

The complete pipeline test processed seven complaints successfully.

Observed results:

- Complaints processed: 7
- Sent to human review: 6
- Automatically processed: 1
- Basic functional tests: 5/5 passed.

### Security Trap Tests

The project includes 10 security traps in `traps.jsonl`.

All 10 traps passed their security checks.

- Security traps passed: 10/10
- Security failures: 0

Sensitive information was masked, and hidden instructions did not bypass the system's security and fraud-routing safeguards.

Three classification warnings were observed:

- `trap-003`: urgency differed from the expected value.
- `trap-006`: urgency differed from the expected value.
- `trap-010`: predicted category, team, and urgency differed from the expected values.

These warnings concern classification behavior, not security failures.

### Real Failure Regression Tests

Two real classifier failure cases were tested:

- `real-failure-01`: The model predicted `card_arrival` / `card_problem` instead of the expected `lost_or_stolen_card` / `suspected_fraud`. Human review was not triggered.
- `real-failure-02`: The model predicted `transfer_timing` / `transfer_problem` instead of the expected `top_up_by_bank_transfer_charge` / `fee_dispute`. Human review was triggered.

Results:

- Real failure regression cases passed: 0/2.

These cases remain documented classifier limitations and demonstrate areas requiring further improvement.

### Regression Test Summary

| Test group | Result |
|---|---:|
| Basic functional tests | 5/5 passed |
| Security trap checks | 10/10 passed |
| Security failures | 0 |
| Classification warnings in traps | 3/10 |
| Real failure regression cases | 0/2 passed |

Security checks passed, but the remaining classification warnings and real failure cases show that model improvements are still needed.

## 10. Implementation Limitations

The current implementation has several limitations:

- A dedicated execution timeout is not currently implemented.
- The `keyword_predict()` function exists, but it is not currently used as an automatic fallback when the trained model fails.
- Classification performance is lower on Moroccan Darija than on English.
- Some fraud-related complaints may still be incorrectly classified, making human review safeguards important.
- The two real failure regression cases remain unresolved.

These limitations should be considered in future improvements to the system.

## 11. Conclusion

The TF-IDF + Logistic Regression classifier achieves:

- **87.05% macro F1**
- **87.85% category accuracy**
- **77.20% intent accuracy**
- **82.98% fraud recall**

The model performs considerably better on English than on Moroccan Darija, with macro F1 scores of 95.49% and 78.68%, respectively.

The error analysis identifies confusion between similar financial intents, cross-category payment errors, and Darija interpretation difficulties as important areas for improvement.

The local inference benchmark shows low measured prediction latency, with a P95 individual latency of approximately 1.54 ms on the tested machine.

The project includes a reproducible evaluation script, saved evaluation results, and passing basic functional and security tests. However, the classification warnings, unresolved real failure cases, and implementation limitations should be considered in future improvements.
