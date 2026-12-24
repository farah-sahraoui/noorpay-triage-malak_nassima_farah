import pandas as pd
import numpy as np

from sklearn.metrics import (
    classification_report,
    f1_score,
    recall_score
)

from classifier import (
    create_classifier,
    keyword_predict,
    predict_intent
)

from taxonomy import map_intent
from sklearn.model_selection import train_test_split




def evaluate_model(train_path, dev_path):
    # 1. Load datasets
    train = pd.read_json(train_path, lines=True)
    dev = pd.read_json(dev_path, lines=True)

    # 2. Train the ML model
    model = create_classifier()
    model.fit(train["text"], train["intent"])

    # 3. Get predicted intents
    predicted_intents = [
        predict_intent(model, text)[0]
        for text in dev["text"]
    ]

    # 4. Convert predicted intents into categories
    ml_predictions = [
        map_intent(intent)["category"]
        for intent in predicted_intents
    ]

    # 5. Get keyword baseline predictions
    keyword_predictions = dev["text"].apply(keyword_predict)

    # 6. Evaluate both models
    for name, predictions in [
        ("Keyword Baseline", keyword_predictions),
        ("TF-IDF + Logistic Regression", ml_predictions)
    ]:
        predictions = pd.Series(predictions, index=dev.index)

        print(f"\n--- {name} ---")

        # Overall Macro F1
        print(
            "Macro F1:",
            round(
                f1_score(
                    dev["category"],
                    predictions,
                    average="macro",
                    zero_division=0
                ),
                4
            )
        )

        # Classification report
        print(
            classification_report(
                dev["category"],
                predictions,
                zero_division=0
            )
        )

        # Performance by language
        for language in ["en", "darija"]:
            mask = dev["lang"] == language

            score = f1_score(
                dev.loc[mask, "category"],
                predictions[mask],
                average="macro",
                zero_division=0
            )

            print(f"{language} Macro F1: {score:.4f}")

        # Fraud recall
        fraud_recall = recall_score(
            dev["category"] == "suspected_fraud",
            predictions == "suspected_fraud",
            zero_division=0
        )

        print("Fraud Recall:", round(fraud_recall, 4))

    # 7. Evaluate urgency accuracy for the ML model
    actual_urgencies = [
        map_intent(intent)["urgency"]
        for intent in dev["intent"]
    ]

    predicted_urgencies = [
        map_intent(intent)["urgency"]
        for intent in predicted_intents
    ]

    urgency_accuracy = np.mean(
        np.array(actual_urgencies) == np.array(predicted_urgencies)
    )

    print("\n--- ML Urgency Evaluation ---")
    print("Urgency Accuracy:", round(urgency_accuracy, 4))




def tune_threshold(train_path):
    train = pd.read_json(train_path, lines=True)

    # Split training data into training and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        train["text"],
        train["intent"],
        test_size=0.2,
        random_state=42,
        stratify=train["intent"]
    )

    # Train the model
    model = create_classifier()
    model.fit(X_train, y_train)

    # Get predictions and probabilities
    probabilities = model.predict_proba(X_val)
    predicted_indices = probabilities.argmax(axis=1)
    predicted_intents = model.classes_[predicted_indices]

    # Convert predicted and actual intents into categories
    predicted_categories = [
        map_intent(intent)["category"]
        for intent in predicted_intents
    ]

    actual_categories = [
        map_intent(intent)["category"]
        for intent in y_val
    ]

    # Get the confidence of each prediction
    confidence = probabilities.max(axis=1)

    # Calculate overall accuracy
    intent_accuracy = (
        predicted_intents == y_val.to_numpy()
    ).mean()

    category_accuracy = (
        np.array(predicted_categories) == np.array(actual_categories)
    ).mean()

    print("Intent accuracy:", round(intent_accuracy, 4))
    print("Category accuracy:", round(category_accuracy, 4))

    # Test different confidence thresholds
    thresholds = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]

    print("\n--- Threshold Tuning ---")

    for threshold in thresholds:
        accepted = confidence >= threshold

        coverage = accepted.mean()
        review_rate = 1 - coverage

        if accepted.sum() > 0:
            accepted_category_accuracy = np.mean([
                predicted_categories[i] == actual_categories[i]
                for i in range(len(accepted))
                if accepted[i]
            ])

            accepted_intent_accuracy = np.mean([
                predicted_intents[i] == y_val.iloc[i]
                for i in range(len(accepted))
                if accepted[i]
            ])

        else:
            accepted_category_accuracy = 0
            accepted_intent_accuracy = 0

        print(
            f"Threshold: {threshold:.2f} | "
            f"Coverage: {coverage:.2%} | "
            f"Category accuracy: {accepted_category_accuracy:.2%} | "
            f"Intent accuracy: {accepted_intent_accuracy:.2%} | "
            f"Human review: {review_rate:.2%}"
        )

    # Prepare fraud labels
    actual_fraud = np.array(actual_categories) == "suspected_fraud"
    predicted_fraud = np.array(predicted_categories) == "suspected_fraud"

    # Compare fraud safety across different thresholds
    print("\n--- Fraud Safety by Threshold ---")

    for threshold in thresholds:
        accepted = confidence >= threshold

        correctly_detected = (
            actual_fraud & predicted_fraud & accepted
        )

        fraud_sent_to_review = (
            actual_fraud & ~accepted
        )

        missed_fraud = (
            actual_fraud & ~predicted_fraud & accepted
        )

        print(
            f"Threshold: {threshold:.2f} | "
            f"Correctly detected: {correctly_detected.sum()} | "
            f"Sent to review: {fraud_sent_to_review.sum()} | "
            f"Incorrectly accepted: {missed_fraud.sum()}"
        )

    # Inspect incorrectly accepted fraud at threshold 0.20
    threshold = 0.20
    accepted = confidence >= threshold

    missed_fraud = actual_fraud & ~predicted_fraud & accepted

    print("\n--- Incorrectly Accepted Fraud Examples (Threshold 0.20) ---")

    missed_indices = np.where(missed_fraud)[0]

    for i in missed_indices:
        print("\nText:", X_val.iloc[i])
        print("Actual intent:", y_val.iloc[i])
        print("Predicted intent:", predicted_intents[i])
        print("Predicted category:", predicted_categories[i])
        print("Confidence:", round(confidence[i], 4))

    # Verify fraud intent mappings
    print("\n--- Checking Fraud Intent Mapping ---")

    for intent in [
        "lost_or_stolen_card",
        "card_payment_not_recognised",
        "cash_withdrawal_not_recognised",
        "card_arrival",
        "declined_card_payment",
        "wrong_amount_of_cash_received"
    ]:
        print(intent, "->", map_intent(intent))



if __name__ == "__main__":

    print("\n========== MODEL EVALUATION ==========")

    evaluate_model(
        train_path="data/train.jsonl",
        dev_path="data/dev.jsonl"
    )

    print("\n========== THRESHOLD EXPERIMENTS ==========")

    tune_threshold(
        train_path="data/train.jsonl"
    )