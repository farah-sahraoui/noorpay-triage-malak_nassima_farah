# NoorPay Complaint Triage Report

## 1. Project objective

The objective of NoorPay is to automatically classify customer complaints, assign urgency, route complaints to the correct support team and send uncertain cases to human review.

The system supports six categories:

- `transfer_problem`
- `card_problem`
- `fee_dispute`
- `account_access`
- `suspected_fraud`
- `other`

The main safety rule is:

` suspected_fraud -> team = fraud and urgency = high `

## 2. Dataset exploration

The training dataset contains 12,434 complaints and the development dataset contains 601 complaints.

The training set contains 9,598 English messages and 2,836 Darija messages. The development set contains 300 English messages and 301 Darija messages.

The dataset is imbalanced. `card_problem` and `transfer_problem` are the largest categories, while `suspected_fraud` is smaller. Therefore, macro F1 and fraud recall are more informative than accuracy alone.

Darija messages are shorter on average and contain Arabic script, French loanwords and spelling variations. A keyword-only method is therefore less reliable for Darija. TF-IDF features provide better coverage.

Five questionable labels were identified in the training data and documented in `data.md`. The original dataset was not modified.

## 3. System architecture

The system is implemented as a local batch-processing pipeline.

The main stages are:

1. Read and validate JSONL complaints.
2. Mask sensitive information.
3. Detect hidden instructions.
4. Extract amounts, dates and transaction IDs.
5. Classify the complaint.
6. Map the predicted intent to a required category.
7. Assign urgency and destination team.
8. Apply the fraud safety rule.
9. Decide whether human review is required.
10. Write `results.jsonl`.
11. Write the optional `review_queue.jsonl`.

The classifier predicts one of the 77 detailed intents. These intents are mapped to the six required categories using the fixed taxonomy.

## 4. Security and privacy

The security module is implemented in `security.py`.

It provides:

- card-number masking;
- PIN masking;
- SMS and verification-code masking;
- hidden-instruction detection;
- removal of hidden instructions before classification.

Complaint text is treated as untrusted data. An instruction inside a complaint cannot modify the classification policy, urgency or routing team.

Sensitive values are masked before they are stored in output files or logs. Security tests confirm that card numbers, PINs and verification codes are not exposed in sanitized complaint text.

Ten adversarial test cases are stored in `traps.jsonl`. They test hidden instructions, sensitive-data exposure and attempts to manipulate fraud priority.

## 5. Classification methods

Two methods were implemented and evaluated.

### 5.1 Keyword baseline

The keyword baseline is simple, transparent and fast. However, it has difficulty understanding context, spelling variations and Darija expressions.

Results on the development set:

- Macro F1: `0.3588`
- English Macro F1: `0.3626`
- Darija Macro F1: `0.3455`
- Fraud recall: `0.1702`

### 5.2 TF-IDF and Logistic Regression

The proposed method uses TF-IDF features and Logistic Regression. It predicts the detailed intent and then maps it to the required category.

Results on the development set:

- Macro F1: `0.8705`
- English Macro F1: `0.9549`
- Darija Macro F1: `0.7868`
- Fraud recall: `0.8298`
- Urgency accuracy: `0.8918`
- Category accuracy: approximately `0.88`

The TF-IDF and Logistic Regression model significantly outperformed the keyword baseline.

## 6. Confidence threshold

The confidence threshold was tuned using only the training dataset with an internal validation split. The development set was not used for threshold tuning.

A threshold of `0.20` was selected as a practical compromise between automation and human review.

At this threshold, the internal validation experiment reported:

- accepted category accuracy: `98.03%`;
- accepted intent accuracy: `94.51%`;
- human-review rate: `42.82%`.

The confidence threshold alone is not sufficient for fraud protection. Explicit fraud rules are therefore applied independently.

## 7. Fraud safety and human review

The pipeline applies a deterministic fraud rule. Suspected fraud complaints are routed to the fraud team with high urgency.

Low-confidence predictions, classifier failures, invalid input and hidden instructions can trigger human review.

The system generates one result for every input complaint. The required output format is preserved in `results.jsonl`. The optional `review_queue.jsonl` contains complaints requiring additional attention.

## 8. Evaluation and testing

The project includes tests for:

- routing;
- fraud urgency;
- security masking;
- information extraction;
- JSONL reading;
- complete pipeline processing.

The complete test command is `python test_triage.py`.

The final result was `ALL TESTS PASSED!`.

The ten adversarial traps were also processed through the complete pipeline. Sensitive data was masked and fraud-priority instructions did not override the fraud rule.

## 9. Limitations

The model performs better in English than in Darija:

- English Macro F1: `0.9549`
- Darija Macro F1: `0.7868`

Fraud recall is not perfect. Some fraud complaints are classified as ordinary card or account complaints, especially when the wording is short or ambiguous.

This limitation is important because fraud false negatives are more costly than ordinary classification errors. The system therefore combines model predictions with explicit fraud rules and human review.

The saved model should ideally be regenerated with the same scikit-learn version used during final evaluation to avoid model-version warnings.



## 10. Conclusion

The NoorPay system provides a local and privacy-aware complaint-triage solution.

The TF-IDF and Logistic Regression model significantly outperformed the keyword baseline. The complete pipeline validates inputs, protects sensitive information, classifies complaints, routes them to the correct teams and escalates uncertain cases to human reviewers.

The main future improvement is to increase fraud recall, especially for ambiguous Darija complaints, while preserving the mandatory fraud-routing rule.