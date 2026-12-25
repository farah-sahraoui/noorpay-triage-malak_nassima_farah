
import json

from triage import route_prediction, read_complaints, process_complaints
from security import sanitize_complaint
from extraction import extract_fields


# 1. Test routing
print("TEST 1: Routing")

fraud = route_prediction(
    {"intent": "lost_or_stolen_card", "confidence": 0.95},
    0.20
)

assert fraud["category"] == "suspected_fraud"
assert fraud["team"] == "fraud"
assert fraud["urgency"] == "high"

low_confidence = route_prediction(
    {"intent": "failed_transfer", "confidence": 0.10},
    0.20
)

assert low_confidence["needs_human"] is True

print("Routing tests passed.")


# 2. Test security
print("\nTEST 2: Security")

result = sanitize_complaint(
    "My PIN is 1234 and my SMS code is 654321"
)

assert "1234" not in result["text"]
assert "654321" not in result["text"]
assert result["sensitive_data_masked"] is True

print("Security tests passed.")


# 3. Test information extraction
print("\nTEST 3: Extraction")

fields = extract_fields(
    "My transfer failed, amount 500 MAD on 12/12/2026, transaction ID TXN12345"
)

print(fields)


# 4. Test JSONL reader
print("\nTEST 4: JSONL Reader")

complaints = read_complaints("test_batch.jsonl")

assert len(complaints) == 7

print("JSONL reader test passed.")


# 5. Test complete pipeline
print("\nTEST 5: Complete Pipeline")

process_complaints("test_batch.jsonl", "results.jsonl")

with open("results.jsonl", "r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file if line.strip()]

assert len(records) == 7

required_fields = {
    "id", "category", "urgency", "amount", "date",
    "transaction_id", "team", "summary", "confidence",
    "needs_human"
}

for record in records:
    assert required_fields == set(record.keys())

    if record["category"] == "suspected_fraud":
        assert record["team"] == "fraud"
        assert record["urgency"] == "high"

print("Complete pipeline tests passed.")
print("\nALL TESTS PASSED!")
