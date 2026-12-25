# NoorPay Complaint Triage Report

## 1. Project objective

The objective of NoorPay is to automatically classify customer complaints, assign an urgency level, route each complaint to the correct support team and send uncertain cases to human review.

The system supports six categories:

- `transfer_problem`
- `card_problem`
- `fee_dispute`
- `account_access`
- `suspected_fraud`
- `other`

The most important safety rule is that every suspected fraud complaint must be routed to the `fraud` team with `high` urgency.

## 2. Dataset exploration

The training dataset contains 12,434 complaints and the development dataset contains 601 complaints.

The training set contains 9,598 English messages and 2,836 Darija messages. The development set contains 300 English messages and 301 Darija messages.

The dataset is imbalanced. `card_problem` and `transfer_problem` are the largest categories, while `suspected_fraud` represents a smaller part of the data. Therefore, macro F1 and fraud recall are more informative than accuracy alone.

Darija messages are generally shorter and contain Arabic script, French loanwords and spelling variations. English keyword rules are therefore not sufficient for Darija. Character and word TF-IDF features provide better coverage.

Five questionable training labels were identified. They were documented in `data.md` without modifying the original dataset.

## 3. Security and privacy

The security module was implemented in `security.py`.

It provides:

- masking of card numbers;
- masking of PINs;
- masking of SMS and verification codes;
- detection of hidden instructions;
- removal of hidden instructions before classification.

Complaint text is treated as untrusted data. Instructions inside a complaint cannot modify the classification policy, urgency or routing team.

The security tests confirm that sensitive values are not present in the sanitized complaint text.

The ten adversarial cases are stored in `traps.jsonl`. They test hidden instructions, sensitive data exposure and fraud-priority manipulation.

## 4. Classification methods

Two methods were evaluated.

### Keyword baseline

The keyword baseline is simple and explainable, but it has difficulty handling context, spelling variations and Darija expressions.

Its overall macro F1 on the development set was:

- Macro F1: 0.3588
- English Macro F1: 0.3626
- Darija Macro F1: 0.3455
- Fraud recall: 0.1702

### TF-IDF and Logistic Regression

The proposed classifier uses TF-IDF features and Logistic Regression. It predicts one of the 77 detailed intents, which are then mapped to the six required categories.

Its results on the development set were:

- Macro F1: 0.8705
- English Macro F1: 0.9549
- Darija Macro F1: 0.7868
- Fraud recall: 0.8298
- Urgency accuracy: 0.8918
- Category accuracy: approximately 0.88

The machine-learning model clearly outperformed the keyword baseline.

## 5. Confidence threshold

The confidence threshold was tuned using only the training dataset and an internal validation split. The development set was not used for threshold tuning.

A threshold of 0.20 was selected as a provisional compromise between automatic coverage and prediction quality.

At this threshold, the validation experiment showed:

- accepted category accuracy: 98.03%;
- accepted intent accuracy: 94.51%;
- human-review rate: 42.82%.

The threshold alone is not sufficient for fraud protection, so explicit fraud rules are also required.

## 6. Pipeline architecture

The pipeline performs the following steps:

1. reads and validates JSONL input;
2. masks sensitive information;
3. detects hidden instructions;
4. extracts amounts, dates and transaction IDs;
5. classifies the complaint;
6. maps the intent to a category, urgency and team;
7. applies fraud safety rules;
8. decides whether human review is required;
9. writes `results.jsonl`;
10. writes the optional `review_queue.jsonl`.

## 7. Limitations

The model performs much better in English than in Darija.

The fraud recall is not perfect. Some fraud complaints are classified as ordinary card or account complaints, especially when the Darija wording is ambiguous. This demonstrates why the fraud safeguard and human-review mechanism are necessary.

The final pipeline test also requires the output schema to contain exactly the mandatory fields specified by the assignment. Additional diagnostic information should remain in the optional review queue and should not change the required `results.jsonl` format.

## 8. Contributions

Nassima contributed to:

- dataset exploration;
- category and language distribution analysis;
- identification of questionable labels;
- English/Darija comparison;
- creation of the ten adversarial traps;
- sensitive-data masking;
- hidden-instruction detection;
- security testing.

Farah contributed to the main triage pipeline, routing, fraud rules and integration.

Malak contributed to the keyword baseline, TF-IDF classifier, threshold tuning and evaluation.

## 9. Conclusion

The TF-IDF and Logistic Regression approach significantly outperformed the keyword baseline. The system provides a practical local solution with privacy protection, fraud routing and human oversight.

Before final submission, the team must:

- fix the mandatory `results.jsonl` schema;
- rerun `test_triage.py`;
- validate the ten traps through the complete pipeline;
- finalize `README.md` and `report.md`;
- retrain the saved model with the same scikit-learn version used for evaluation.