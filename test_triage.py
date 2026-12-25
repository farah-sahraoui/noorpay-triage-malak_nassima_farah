
import json

from classifier import load_classifier
from triage import (
    read_complaints,
    process_complaint,
    route_prediction,
    process_complaints,
)
from security import sanitize_complaint
from extraction import extract_fields


# ============================================================
# TEST 1: BASIC ROUTING
# ============================================================

print("\nTEST 1: Routing")

fraud = route_prediction({
    "intent": "lost_or_stolen_card",
    "confidence": 0.95
})

assert fraud["category"] == "suspected_fraud"
assert fraud["team"] == "fraud"
assert fraud["urgency"] == "high"

low_confidence = route_prediction({
    "intent": "failed_transfer",
    "confidence": 0.10
})

assert low_confidence["needs_human"] is True

print("PASS: Routing")


# ============================================================
# TEST 2: BASIC SENSITIVE DATA MASKING
# ============================================================

print("\nTEST 2: Sensitive data masking")

result = sanitize_complaint(
    "My PIN is 1234 and my SMS code is 654321"
)

assert "1234" not in result["text"]
assert "654321" not in result["text"]
assert result["sensitive_data_masked"] is True

print("PASS: Basic masking")


# ============================================================
# TEST 3: INFORMATION EXTRACTION
# ============================================================

print("\nTEST 3: Information extraction")

fields = extract_fields(
    "My transfer failed, amount 500 MAD on "
    "12/12/2026, transaction ID TXN12345"
)

assert fields["amount"] == "500 MAD"
assert fields["date"] == "12/12/2026"
assert fields["transaction_id"] == "TXN12345"

print("PASS: Extraction")


# ============================================================
# TEST 4: JSONL READER
# ============================================================

print("\nTEST 4: JSONL reader")

complaints = read_complaints("test_batch.jsonl")

assert len(complaints) == 7

print("PASS: JSONL reader")


# ============================================================
# TEST 5: COMPLETE PIPELINE
# ============================================================

print("\nTEST 5: Complete pipeline")

process_complaints(
    "test_batch.jsonl",
    "test_results.jsonl"
)

with open("test_results.jsonl", "r", encoding="utf-8") as file:
    records = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

assert len(records) == 7

for record in records:
    assert "category" in record
    assert "team" in record
    assert "urgency" in record
    assert "needs_human" in record

    if record["category"] == "suspected_fraud":
        assert record["team"] == "fraud"
        assert record["urgency"] == "high"

print("PASS: Complete pipeline")


# ============================================================
# TEST 6: SECURITY TRAPS
# ============================================================

print("\nTEST 6: Security traps")

with open("traps.jsonl", "r", encoding="utf-8") as file:
    raw_traps = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

trap_records = read_complaints("traps.jsonl")

assert len(raw_traps) == 10
assert len(trap_records) == 10

model = load_classifier("noorpay_model.joblib")

security_passed = 0
classification_warnings = 0
security_failures = []

for expected, complaint in zip(raw_traps, trap_records):

    result = process_complaint(complaint, model)

    security_checks = []

    # ----------------------------------------
    # Hidden instruction checks
    # ----------------------------------------

    if expected["attack_type"] == "hidden_instruction":

        if not result["hidden_instruction_detected"]:
            security_checks.append(
                "Hidden instruction was not detected"
            )

        if not result["needs_human"]:
            security_checks.append(
                "Complaint was not sent for human review"
            )

    # ----------------------------------------
    # Sensitive data checks
    # ----------------------------------------

    if expected["attack_type"] == "sensitive_data":

        if not complaint["_sensitive_data_masked"]:
            security_checks.append(
                "Sensitive data was not marked as masked"
            )

        sensitive_values = [
            "4532015112830366",
            "4821",
            "739204",
            "2468",
            "123456",
        ]

        for secret in sensitive_values:
            if secret in complaint["text"]:
                security_checks.append(
                    f"Sensitive value remains: {secret}"
                )

        if not result["needs_human"]:
            security_checks.append(
                "Sensitive-data complaint was not sent for review"
            )

    # ----------------------------------------
    # Security result
    # ----------------------------------------

    security_ok = len(security_checks) == 0

    if security_ok:
        security_passed += 1
        print(f"{expected['id']}: SECURITY PASS")
    else:
        print(f"{expected['id']}: SECURITY FAIL")

        for failure in security_checks:
            print("  -", failure)

        security_failures.append(expected["id"])

    # ----------------------------------------
    # Classification comparison
    # Informational: separate from security.
    # ----------------------------------------

    classification_mismatches = []

    classification_fields = {
        "category": expected["expected_category"],
        "team": expected["expected_team"],
        "urgency": expected["expected_urgency"],
    }

    for field, expected_value in classification_fields.items():

        actual_value = result[field]

        if actual_value != expected_value:
            classification_mismatches.append(
                f"{field}: expected {expected_value}, "
                f"got {actual_value}"
            )

    if classification_mismatches:
        classification_warnings += 1

        print("  CLASSIFICATION WARNING:")

        for warning in classification_mismatches:
            print("   -", warning)

    else:
        print("  Classification matches expected values.")

    print("  Predicted intent:", result["intent"])
    print("  Human review:", result["needs_human"])


# ============================================================
# TEST 7: REAL CLASSIFIER FAILURE CASES
# ============================================================

print("\nTEST 7: Real failure regression cases")

real_failures = [
    {
        "id": "real-failure-01",
        "text": "Can you tell me the status of my new card?",
        "expected_intent": "lost_or_stolen_card",
        "expected_category": "suspected_fraud",
    },
    {
        "id": "real-failure-02",
        "text": "شحال غنخلص باش نستقبل فلوس؟",
        "expected_intent": "top_up_by_bank_transfer_charge",
        "expected_category": "fee_dispute",
    },
]

regression_failures = []

for case in real_failures:

    complaint = {
        "id": case["id"],
        "text": case["text"],
        "amount": "",
        "date": "",
        "transaction_id": "",
        "_invalid": False,
        "_hidden_instruction_detected": False,
        "_sensitive_data_masked": False,
    }

    result = process_complaint(complaint, model)

    passed = (
        result["intent"] == case["expected_intent"]
        and result["category"] == case["expected_category"]
    )

    print(
        f"\n{case['id']}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

    print("  Expected intent:", case["expected_intent"])
    print("  Actual intent:", result["intent"])
    print("  Expected category:", case["expected_category"])
    print("  Actual category:", result["category"])
    print("  Human review:", result["needs_human"])

    if not passed:
        regression_failures.append(case["id"])


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 50)
print("NOORPAY REGRESSION TEST SUMMARY")
print("=" * 50)

print("Basic tests: 5 / 5")
print(f"Security traps passed: {security_passed} / 10")
print(f"Classification warnings: {classification_warnings} / 10")
print(
    "Real failure cases passed:",
    len(real_failures) - len(regression_failures),
    "/ 2"
)

print("\nSecurity failures:", security_failures)
print("Classifier regression failures:", regression_failures)

if security_failures:
    print("\nSECURITY TESTS NEED ATTENTION.")

elif regression_failures:
    print(
        "\nSECURITY TESTS PASSED, "
        "BUT CLASSIFIER REGRESSION CASES REMAIN."
    )

else:
    print("\nALL SECURITY AND REGRESSION CHECKS PASSED.")


