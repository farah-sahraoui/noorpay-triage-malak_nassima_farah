import json
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from classifier import load_classifier
from taxonomy import map_intent


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

DEV_PATH = PROJECT_DIR / "data" / "dev.jsonl"
MODEL_PATH = PROJECT_DIR / "noorpay_model.joblib"
OUTPUT_PATH = PROJECT_DIR / "evaluation_results.json"

CATEGORIES = [
    "transfer_problem",
    "card_problem",
    "fee_dispute",
    "account_access",
    "suspected_fraud",
    "other",
]

LANGUAGES = ["en", "darija"]


# ============================================================
# 2. CONVERT INTENTS INTO CATEGORIES
# ============================================================

def intent_to_category(intent):
    """Map an intent label to its category."""

    result = map_intent(intent)

    if isinstance(result, dict):
        return result["category"]

    raise ValueError(f"Unexpected mapping for intent: {intent}")


# ============================================================
# 3. CALCULATE CLASSIFICATION METRICS
# ============================================================

def calculate_metrics(actual, predicted):

    actual = np.asarray(actual)
    predicted = np.asarray(predicted)

    if len(actual) == 0:
        return {
            "samples": 0,
            "accuracy": None,
            "macro_precision": None,
            "macro_recall": None,
            "macro_f1": None,
            "weighted_f1": None,
            "per_category": {},
            "fraud_recall": None,
        }

    precision = precision_score(
        actual,
        predicted,
        labels=CATEGORIES,
        average="macro",
        zero_division=0,
    )

    recall = recall_score(
        actual,
        predicted,
        labels=CATEGORIES,
        average="macro",
        zero_division=0,
    )

    macro_f1 = f1_score(
        actual,
        predicted,
        labels=CATEGORIES,
        average="macro",
        zero_division=0,
    )

    weighted_f1 = f1_score(
        actual,
        predicted,
        labels=CATEGORIES,
        average="weighted",
        zero_division=0,
    )

    # Metrics for each category
    per_category = {}

    for category in CATEGORIES:

        actual_binary = actual == category
        predicted_binary = predicted == category

        per_category[category] = {
            "precision": float(
                precision_score(
                    actual_binary,
                    predicted_binary,
                    zero_division=0,
                )
            ),
            "recall": float(
                recall_score(
                    actual_binary,
                    predicted_binary,
                    zero_division=0,
                )
            ),
            "f1": float(
                f1_score(
                    actual_binary,
                    predicted_binary,
                    zero_division=0,
                )
            ),
            "support": int(actual_binary.sum()),
        }

    # Fraud recall
    actual_fraud = actual == "suspected_fraud"
    predicted_fraud = predicted == "suspected_fraud"

    fraud_recall = recall_score(
        actual_fraud,
        predicted_fraud,
        zero_division=0,
    )

    return {
        "samples": int(len(actual)),
        "accuracy": float(accuracy_score(actual, predicted)),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
        "per_category": per_category,
        "fraud_recall": float(fraud_recall),
    }


# ============================================================
# 4. EVALUATE THE SAVED MODEL
# ============================================================

def evaluate_model():

    print("\n========== NOORPAY MODEL EVALUATION ==========")

    # Check required files
    if not DEV_PATH.exists():
        raise FileNotFoundError(
            f"Development dataset not found: {DEV_PATH}"
        )

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    # Load development dataset
    dev = pd.read_json(DEV_PATH, lines=True)

    required_columns = {"text", "intent", "category", "lang"}

    missing_columns = required_columns - set(dev.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns in dev.jsonl: {missing_columns}"
        )

    if dev.empty:
        raise ValueError("The development dataset is empty.")

    # Verify category labels against the taxonomy
    actual_categories = [
        intent_to_category(intent)
        for intent in dev["intent"]
    ]

    if actual_categories != dev["category"].tolist():
        raise ValueError(
            "The category column does not match the intent taxonomy."
        )

    # Load the exact trained model used by the project
    print("\nLoading saved classifier...")

    model = load_classifier(str(MODEL_PATH))

    # Predict intents
    print("Predicting development examples...")

    predicted_intents = model.predict(
        dev["text"].tolist()
    )

    # Convert predictions into categories
    predicted_categories = [
        intent_to_category(intent)
        for intent in predicted_intents
    ]

    actual_categories = np.asarray(actual_categories)
    predicted_categories = np.asarray(predicted_categories)

    # Overall metrics
    overall = calculate_metrics(
        actual_categories,
        predicted_categories,
    )

    # Intent-level accuracy
    intent_accuracy = accuracy_score(
        dev["intent"],
        predicted_intents,
    )

    # Confusion matrix
    matrix = confusion_matrix(
        actual_categories,
        predicted_categories,
        labels=CATEGORIES,
    )

    confusion_matrix_data = {
        "labels": CATEGORIES,
        "actual_rows_predicted_columns": matrix.tolist(),
    }

    # Separate English and Darija metrics
    language_results = {}

    for language in LANGUAGES:

        mask = (
            dev["lang"]
            .astype(str)
            .str.lower()
            .to_numpy() == language
        )

        language_results[language] = calculate_metrics(
            actual_categories[mask],
            predicted_categories[mask],
        )

    # Build structured evaluation results
    results = {
        "evaluation_info": {
            "model": "TF-IDF + Logistic Regression",
            "model_file": MODEL_PATH.name,
            "dataset": "data/dev.jsonl",
            "evaluation_split": "development",
            "total_examples": int(len(dev)),
            "categories": CATEGORIES,
            "language_groups": LANGUAGES,
        },

        "overall": overall,

        "intent_accuracy": float(intent_accuracy),

        "by_language": language_results,

        "confusion_matrix": confusion_matrix_data,
    }

    # Save results as JSON
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # Print summary
    print("\n========== OVERALL RESULTS ==========")

    print(f"Examples: {overall['samples']}")
    print(f"Category accuracy: {overall['accuracy']:.4f}")
    print(f"Intent accuracy: {intent_accuracy:.4f}")
    print(f"Macro precision: {overall['macro_precision']:.4f}")
    print(f"Macro recall: {overall['macro_recall']:.4f}")
    print(f"Macro F1: {overall['macro_f1']:.4f}")
    print(f"Weighted F1: {overall['weighted_f1']:.4f}")
    print(f"Fraud recall: {overall['fraud_recall']:.4f}")

    print("\n========== PER-CATEGORY RESULTS ==========")

    for category, metrics in overall["per_category"].items():

        print(f"\n{category}")
        print(f"  Precision: {metrics['precision']:.4f}")
        print(f"  Recall:    {metrics['recall']:.4f}")
        print(f"  F1:        {metrics['f1']:.4f}")
        print(f"  Support:   {metrics['support']}")

    print("\n========== LANGUAGE RESULTS ==========")

    for language, metrics in language_results.items():

        print(f"\n{language.upper()}")
        print(f"  Examples:  {metrics['samples']}")

        if metrics["samples"] > 0:
            print(f"  Accuracy:  {metrics['accuracy']:.4f}")
            print(f"  Precision: {metrics['macro_precision']:.4f}")
            print(f"  Recall:    {metrics['macro_recall']:.4f}")
            print(f"  Macro F1:  {metrics['macro_f1']:.4f}")
            print(f"  Fraud recall: {metrics['fraud_recall']:.4f}")

    print("\n========== CONFUSION MATRIX ==========")

    print(
        pd.DataFrame(
            matrix,
            index=CATEGORIES,
            columns=CATEGORIES,
        )
    )

    print("\nEvaluation results saved to:")
    print(OUTPUT_PATH)

    return results


# ============================================================
# 5. MAIN
# ============================================================

if __name__ == "__main__":

    evaluate_model()
