from triage import route_prediction

tests = [
    {"intent": "failed_transfer", "confidence": 0.95},
    {"intent": "lost_or_stolen_card", "confidence": 0.95},
    {"intent": "age_limit", "confidence": 0.95},
    {"intent": "unknown_intent", "confidence": 0.95},
    {"intent": "failed_transfer", "confidence": 0.30},
]

for prediction in tests:
    print(route_prediction(prediction, 0.60))