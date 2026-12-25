# NoorPay Complaint Triage

NoorPay is a local complaint-classification and routing system.

It classifies customer complaints, assigns urgency, routes complaints to support teams and sends uncertain cases to human review.

## Categories

The system supports six categories:

- `transfer_problem`
- `card_problem`
- `fee_dispute`
- `account_access`
- `suspected_fraud`
- `other`

Every suspected fraud complaint must be routed to:

    team = fraud
    urgency = high

## Project structure

- `triage.py`: main complaint-processing pipeline
- `classifier.py`: keyword baseline and machine-learning classifier
- `evaluate.py`: model evaluation and confidence-threshold experiments
- `security.py`: sensitive-data masking and hidden-instruction detection
- `extraction.py`: amount, date and transaction-ID extraction
- `taxonomy.py`: fixed intent-to-category mapping
- `app.py`: Streamlit dashboard interface
- `data.md`: dataset exploration
- `traps.jsonl`: adversarial security tests
- `design.md`: system design document
- `report.md`: final project report
- `test_triage.py`: integration tests
- `data/train.jsonl`: training dataset
- `data/dev.jsonl`: development dataset

## Installation

Install the required Python dependencies:

    pip install -r requirements.txt

## Run the pipeline

The input must be a JSONL file containing an ID and complaint text.

Example input:

    {"id":"example-001","text":"My card payment was declined."}

Run the pipeline with:

    python triage.py sample_complaints.jsonl --output results.jsonl --review review_queue.jsonl

The pipeline creates:

- `results.jsonl`: one result for every complaint;
- `review_queue.jsonl`: complaints requiring human review.

## Required output

Each result contains the mandatory fields:

- `id`
- `category`
- `urgency`
- `amount`
- `date`
- `transaction_id`
- `team`
- `summary`
- `confidence`
- `needs_human`

## Streamlit dashboard

The project includes an interactive Streamlit dashboard implemented in `app.py`.

Launch the dashboard with:

    streamlit run app.py

The dashboard provides the following pages:

- Overview;
- Complaints;
- Process Complaint;
- Human Review;
- Fraud & Security;
- Model Performance.

The dashboard allows users to:

- process one complaint manually;
- upload a JSONL batch;
- view classification results;
- filter complaints;
- inspect human-review cases;
- monitor suspected fraud cases;
- download results and review queues;
- visualize operational confidence and category information.

The dashboard uses the existing NoorPay pipeline. It does not replace the required JSONL interface or the formal evaluation performed by `evaluate.py`.

## Security features

The security module protects complaint data by masking:

- card numbers;
- PINs;
- SMS codes;
- verification codes.

It also detects hidden instructions in complaint text.

Complaint text is treated as untrusted data. Hidden instructions cannot change:

- the predicted category;
- the urgency;
- the destination team;
- the fraud safety rule.

## Fraud safety rule

Every suspected fraud complaint must be routed as follows:

    category = suspected_fraud
    team = fraud
    urgency = high

This rule has priority over the classifier prediction.

## Run the tests

Run the complete integration test suite with:

    python test_triage.py

The expected final message is:

    ALL TESTS PASSED!

The tests verify:

- routing;
- fraud urgency;
- sensitive-data masking;
- information extraction;
- JSONL reading;
- complete pipeline processing.

## Run the adversarial traps

The ten adversarial cases are stored in `traps.jsonl`.

They test:

- hidden instructions;
- attempts to change urgency;
- attempts to change routing teams;
- sensitive-data exposure;
- fraud-priority manipulation.

Run the pipeline on the traps with:

    python triage.py traps.jsonl --output traps_results.jsonl --review traps_review.jsonl

## Run the evaluation

Run the evaluation with:

    python evaluate.py

On Windows, use UTF-8 output if necessary:

    $env:PYTHONIOENCODING="utf-8"
    python evaluate.py

The evaluation reports:

- overall macro F1;
- English macro F1;
- Darija macro F1;
- per-category performance;
- fraud recall;
- urgency accuracy;
- confidence-threshold experiments.

## Machine-learning approach

The project compares two methods:

1. A keyword-based baseline.
2. TF-IDF features with Logistic Regression.

The classifier predicts one of the 77 detailed intents. The predicted intent is then mapped to one of the six required categories using the fixed taxonomy.

## Dataset

The project uses:

- `train.jsonl` for model training;
- an internal split of the training data for threshold tuning;
- `dev.jsonl` for final evaluation.

The development dataset must not be used for training or threshold tuning.

## Limitations

The model performs better in English than in Darija because Darija contains spelling variations, Arabic script and mixed-language expressions.

Fraud recall is not perfect. Some short or ambiguous fraud complaints may be classified incorrectly. For this reason, the system uses explicit fraud rules and human review as safety mechanisms.

The saved model should ideally be regenerated with the same scikit-learn version used during final evaluation.

## License and data sources

NoorPay is a fictional project created for academic purposes.

The dataset is based on public banking-intent datasets and is used according to the assignment instructions.
## Team

This project was developed by:

- BRINA NASSIMA
- EL MALLOUKY MALAK 
- SAHRAOUI FARAH