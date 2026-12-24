import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from taxonomy import map_intent


CATEGORY_KEYWORDS = {
    "suspected_fraud": [
        "stolen card", "stole my card", "stole my phone",
        "stolen phone", "someone used my card",
        "unauthorized", "not my transaction",
        "fraud", "scam", "suspicious transaction",
        "سرق", "تسرقات", "احتيال"
    ],
    "transfer_problem": [
        "transfer", "bank transfer", "money not received",
        "transfer not arrived", "recipient", "iban",
        "virement", "تحويل", "التحويل", "ماوصلش"
    ],
    "fee_dispute": [
        "fee", "extra charge", "charged twice",
        "charged more", "unexpected charge",
        "commission", "frais", "رسوم", "اقتطاع"
    ],
    "card_problem": [
        "card declined", "card stuck", "atm",
        "cash withdrawal", "card not working",
        "card payment", "apple pay", "google pay",
        "البطاقة", "الكارت"
    ],
    "account_access": [
        "login", "log in", "password",
        "can't access", "cannot access",
        "cannot access my account", "access my account",
        "locked account", "close my account",
        "terminate account", "forgot password",
        "الحساب", "كلمة السر", "نسد الحساب"
    ]
}


def create_classifier():
    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True
        )),
        ("classifier", LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ))
    ])

    return model

def train_classifier(train_path, model_path="noorpay_model.joblib"):
    data = pd.read_json(train_path, lines=True)

    X_train = data["text"]
    y_train = data["intent"]

    model = create_classifier()
    model.fit(X_train, y_train)

    joblib.dump(model, model_path)

    return model


def load_classifier(model_path="noorpay_model.joblib"):
    model = joblib.load(model_path)
    return model


def predict_intent(model, text):
    probabilities = model.predict_proba([text])[0]

    predicted_index = probabilities.argmax()

    intent = model.classes_[predicted_index]
    confidence = probabilities[predicted_index]

    return intent, float(confidence)


def predict_complaint(model, text):
    intent, confidence = predict_intent(model, text)

    result = map_intent(intent)
    result["confidence"] = confidence

    return result


def keyword_predict(text):
    text = str(text).lower()

    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        scores[category] = sum(
            keyword in text for keyword in keywords
        )

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:
        return "other"

    return best_category