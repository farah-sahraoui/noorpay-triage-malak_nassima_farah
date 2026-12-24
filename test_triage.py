
from triage import route_prediction, read_complaints, mask_sensitive_data
from triage import extract_information

# 1. Test routing
tests = [
    {"intent": "failed_transfer", "confidence": 0.95},
    {"intent": "lost_or_stolen_card", "confidence": 0.95},
    {"intent": "age_limit", "confidence": 0.95},
    {"intent": "unknown_intent", "confidence": 0.95},
    {"intent": "failed_transfer", "confidence": 0.30},
]

print("Testing routing:")
for prediction in tests:
    print(route_prediction(prediction, 0.60))


# 2. Test JSONL reader
print("\nTesting JSONL reader:")

complaints = read_complaints("test_input.jsonl")

for complaint in complaints:
    print(complaint)


# 3. Test sensitive data masking
print("\nTesting sensitive data masking:")

examples = [
    "My PIN is 1234",
    "My SMS code is 654321",
    "My card number is 1234 5678 9012 3456"
]

for example in examples:
    print(mask_sensitive_data(example))
print("\nTesting information extraction:")

examples = [
    "My transfer failed, amount 500 MAD on 12/12/2026, transaction ID TXN12345",
    "I have a problem with my account"
]

for example in examples:
    print(extract_information(example))