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

```text
team = fraud
urgency = high
Installation
Create or activate a Python environment, then install the dependencies:
pip install -r requirements.txt