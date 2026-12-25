

# NoorPay Complaint Triage Pipeline
# Complete batch processing with security, extraction,
# classification, routing, fraud protection, and human review.

import argparse
import json
import math
import re
import time
from pathlib import Path

from classifier import (
    load_classifier,
    predict_complaint,
    train_classifier,
)

from taxonomy import map_intent
from security import sanitize_complaint
from extraction import extract_fields


DEFAULT_CONFIDENCE_THRESHOLD = 0.20


# --------------------------------------------------
# 1. READ AND SANITIZE COMPLAINTS
# --------------------------------------------------

def read_complaints(input_path):
    """Read JSONL complaints and sanitize them before processing."""

    complaints = []

    with open(input_path, "r", encoding="utf-8-sig") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                complaint = json.loads(line)

                if not isinstance(complaint, dict):
                    raise ValueError("Complaint must be a JSON object")

                complaint_id = complaint.get("id", f"line_{line_number}")

                if complaint_id is None:
                    complaint_id = f"line_{line_number}"

                original_text = complaint.get("text", "")

                invalid = (
                    "text" not in complaint
                    or not isinstance(original_text, str)
                )

                if invalid:
                    original_text = ""

                security = sanitize_complaint(original_text)
                safe_text = security["text"]

                extracted = extract_fields(safe_text)

                complaints.append({
                    "id": complaint_id,
                    "text": safe_text,
                    "amount": extracted["amount"],
                    "date": extracted["date"],
                    "transaction_id": extracted["transaction_id"],
                    "_invalid": invalid,
                    "_hidden_instruction_detected":
                        security["hidden_instruction_detected"],
                    "_sensitive_data_masked":
                        security["sensitive_data_masked"],
                })

            except Exception:
                complaints.append({
                    "id": f"line_{line_number}",
                    "text": "",
                    "amount": "",
                    "date": "",
                    "transaction_id": "",
                    "_invalid": True,
                    "_hidden_instruction_detected": False,
                    "_sensitive_data_masked": False,
                })

    return complaints


# --------------------------------------------------
# 2. FRAUD-RISK SAFEGUARD
# --------------------------------------------------

# These patterns detect explicit signs of unauthorized activity.
# They deliberately avoid treating every card complaint as fraud.

FRAUD_RISK_PATTERNS = [
    (
        "card_payment_not_recognised",
        re.compile(
            r"\b("
            r"i\s+did(?:\s+not|n't)\s+(?:make|authorize|authorise)"
            r"|i\s+never\s+(?:made|authorized|authorised)"
            r"|i\s+don't\s+recognize"
            r"|i\s+do\s+not\s+recognize"
            r"|i\s+don't\s+recognise"
            r"|i\s+do\s+not\s+recognise"
            r"|i\s+cannot\s+recognize"
            r"|i\s+cannot\s+recognise"
            r"|not\s+my"
            r"|unauthorized"
            r"|unauthorised"
            r"|without\s+my\s+permission"
            r"|without\s+my\s+consent"
            r")\b"
            r".{0,70}\b(payment|transaction|charge|purchase|card)\b"
            r"|\b(payment|transaction|charge|purchase)\b"
            r".{0,70}\b("
            r"unauthorized|unauthorised|not\s+mine|unknown|unrecognized"
            r"|unrecognised|not\s+recognized|not\s+recognised"
            r")\b",
            re.IGNORECASE,
        ),
    ),
    (
        "lost_or_stolen_card",
        re.compile(
            r"\b("
            r"my\s+card\s+(?:was\s+)?(?:stolen|lost)"
            r"|card\s+(?:was\s+)?(?:stolen|lost)"
            r"|someone\s+stole\s+my\s+card"
            r"|my\s+wallet\s+(?:was\s+)?stolen"
            r"|my\s+wallet\s+is\s+missing"
            r"|my\s+card\s+is\s+missing"
            r"|my\s+card\s+has\s+disappeared"
            r")\b",
            re.IGNORECASE,
        ),
    ),
    (
        "compromised_card",
        re.compile(
            r"\b("
            r"my\s+account\s+(?:was\s+)?hacked"
            r"|my\s+card\s+(?:was\s+)?hacked"
            r"|someone\s+(?:hacked|accessed)\s+my\s+account"
            r"|someone\s+used\s+my\s+card"
            r"|someone\s+used\s+my\s+account"
            r"|suspicious\s+(?:activity|transactions?)"
            r"|unusual\s+transactions?"
            r"|strange\s+transactions?"
            r"|my\s+account\s+is\s+compromised"
            r")\b",
            re.IGNORECASE,
        ),
    ),
]

# Explicit Darija / Arabic signals.
# Keep these specific to avoid flagging ordinary card complaints.

ARABIC_FRAUD_PATTERNS = [
    (
        "card_payment_not_recognised",
        re.compile(
            r"مادرتش\s+هاد\s+الدفع\s+بالكارت"
            r"|لم\s+أقم\s+بهذا\s+الدفع"
            r"|لم\s+أقم\s+بهذه\s+العملية",
        ),
    ),
    (
        "lost_or_stolen_card",
        re.compile(
            r"(?:تسرق|تسرقات|سرقو)\s*"
            r".{0,30}(?:الكارت|البطاقة|المحفظة)"
            r"|(?:الكارت|البطاقة|المحفظة)"
            r".{0,30}(?:تسرق|تسرقات)",
        ),
    ),
    (
        "compromised_card",
        re.compile(
            r"معاملات\s+غريبة"
            r"|عمليات\s+مشبوهة"
            r"|الحساب\s+ديالي\s+تهكر"
            r"|الحساب\s+ديالي\s+مخترق"
            r"|واش\s+تهكر",
        ),
    ),
]


def detect_fraud_risk(text):
    """
    Return a fraud intent when the complaint contains an explicit
    unauthorized-activity signal. Otherwise return None.
    """

    if not isinstance(text, str) or not text.strip():
        return None

    for intent, pattern in FRAUD_RISK_PATTERNS:
        if pattern.search(text):
            return intent

    for intent, pattern in ARABIC_FRAUD_PATTERNS:
        if pattern.search(text):
            return intent

    return None


# --------------------------------------------------
# 3. ROUTING
# --------------------------------------------------

def route_prediction(
    prediction,
    confidence_threshold=DEFAULT_CONFIDENCE_THRESHOLD,
    force_human=False
):
    """Map a predicted intent to category, urgency and team."""

    intent = prediction.get("intent", "unknown")

    try:
        confidence = float(prediction.get("confidence", 0.0))

        if not math.isfinite(confidence):
            confidence = 0.0

    except (TypeError, ValueError):
        confidence = 0.0

    confidence = max(0.0, min(1.0, confidence))

    routing = map_intent(intent)

    needs_human = (
        force_human
        or intent == "unknown"
        or bool(prediction.get("needs_human", False))
        or confidence < confidence_threshold
    )

    routing.update({
        "confidence": confidence,
        "needs_human": needs_human,
    })

    return routing


# --------------------------------------------------
# 4. CREATE A SUMMARY
# --------------------------------------------------

def make_summary(text):

    if not isinstance(text, str) or not text.strip():
        return "The complaint requires further review."

    # Keep the first sentence of the sanitized complaint.
    sentences = re.split(r"(?<=[.!?؟])\s+", text.strip())

    summary = sentences[0].strip()

    if len(summary) > 250:
        summary = summary[:247] + "..."

    return summary


# --------------------------------------------------
# 5. PROCESS ONE COMPLAINT
# --------------------------------------------------

def process_complaint(
    complaint,
    model,
    confidence_threshold=DEFAULT_CONFIDENCE_THRESHOLD
):
    """Classify, route, and decide whether human review is required."""

    safe_text = complaint.get("text", "")

    if not isinstance(safe_text, str):
        safe_text = ""

    review_reasons = []

    if complaint.get("_invalid"):
        review_reasons.append("invalid_input")

    if complaint.get("_hidden_instruction_detected"):
        review_reasons.append("hidden_instruction_detected")

    if not safe_text.strip():
        review_reasons.append("empty_complaint")

    # Predict only when a valid complaint and model are available.
    if model is None or not safe_text.strip():

        prediction = {
            "intent": "unknown",
            "confidence": 0.0,
            "needs_human": True,
        }

        if model is None:
            review_reasons.append("classifier_unavailable")

    else:

        try:
            prediction = predict_complaint(model, safe_text)

            if not isinstance(prediction, dict):
                raise ValueError("Classifier returned an invalid prediction")

        except Exception:
            prediction = {
                "intent": "unknown",
                "confidence": 0.0,
                "needs_human": True,
            }

            review_reasons.append("classifier_error")

    # --------------------------------------------------
    # Independent fraud-risk check
    # --------------------------------------------------

    fraud_intent = detect_fraud_risk(safe_text)

    if fraud_intent is not None:

        # Override the model's intent when explicit fraud risk is detected.
        # Keep the original model confidence unchanged.
        prediction = {
            **prediction,
            "intent": fraud_intent,
            "needs_human": True,
        }

        review_reasons.append("fraud_risk_rule")

    intent = prediction.get("intent", "unknown")

    if intent == "unknown":
        review_reasons.append("unknown_intent")

    if prediction.get("needs_human", False):
        review_reasons.append("classifier_flagged_review")

    routing = route_prediction(
        prediction,
        confidence_threshold,
        force_human=bool(review_reasons)
    )

    if routing["confidence"] < confidence_threshold:
        review_reasons.append("low_confidence")

    # Every complaint routed to suspected fraud requires human review,
    # regardless of whether the classifier or the independent rule found it.
    if routing["category"] == "suspected_fraud":
        review_reasons.append("suspected_fraud")

    needs_human = bool(review_reasons)

    # map_intent applies the fixed taxonomy.
    # Fraud intents must map to suspected_fraud,
    # high urgency, and the fraud team.

    summary = make_summary(safe_text)

    return {
        "id": complaint["id"],
        "intent": intent,
        "category": routing["category"],
        "urgency": routing["urgency"],
        "amount": complaint.get("amount", ""),
        "date": complaint.get("date", ""),
        "transaction_id": complaint.get("transaction_id", ""),
        "team": routing["team"],
        "summary": summary,
        "confidence": round(routing["confidence"], 4),
        "needs_human": needs_human,
        "review_reasons": sorted(set(review_reasons)),
        "sensitive_data_masked":
            complaint.get("_sensitive_data_masked", False),
        "hidden_instruction_detected":
            complaint.get("_hidden_instruction_detected", False),
    }

# --------------------------------------------------
# 6. WRITE JSONL FILES
# --------------------------------------------------

# --------------------------------------------------
# 6. WRITE JSONL FILES
# --------------------------------------------------

def write_jsonl(records, output_path, required_fields_only=False):
    """Write records to a JSONL file."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    required_fields = [
        "id",
        "category",
        "urgency",
        "amount",
        "date",
        "transaction_id",
        "team",
        "summary",
        "confidence",
        "needs_human"
    ]

    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:

            if required_fields_only:
                record = {
                    field: record.get(field, "")
                    for field in required_fields
                }

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

def write_results(records, output_path="results.jsonl"):
    """Write only the 10 mandatory output fields."""

    output_fields = [
        "id",
        "category",
        "urgency",
        "amount",
        "date",
        "transaction_id",
        "team",
        "summary",
        "confidence",
        "needs_human"
    ]


    with open(output_path, "w", encoding="utf-8") as file:

        for record in records:

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

            clean_record = {
                field: record.get(field, "")
                for field in output_fields
            }
            file.write(json.dumps(clean_record, ensure_ascii=False) + "\n")




# --------------------------------------------------
# 7. RUN THE COMPLETE PIPELINE
# --------------------------------------------------

def run_pipeline(
    input_path,
    output_path="results.jsonl",
    review_path="review_queue.jsonl",
    model_path="noorpay_model.joblib",
    confidence_threshold=DEFAULT_CONFIDENCE_THRESHOLD
):

    if not 0 <= confidence_threshold <= 1:
        raise ValueError("Confidence threshold must be between 0 and 1.")

    input_resolved = Path(input_path).resolve()
    output_resolved = Path(output_path).resolve()
    review_resolved = Path(review_path).resolve()

    if input_resolved in (output_resolved, review_resolved):
        raise ValueError("Output files must not overwrite the input file.")

    if output_resolved == review_resolved:
        raise ValueError("Results and review files must be different.")

    start_time = time.perf_counter()

    complaints = read_complaints(input_path)

    project_dir = Path(__file__).resolve().parent

    model_file = Path(model_path)

    if not model_file.is_absolute():
        model_file = project_dir / model_file

    train_path = project_dir / "data" / "train.jsonl"

    model = None

    # Load the existing trained model.
    try:

        if model_file.exists():
            model = load_classifier(str(model_file))
            print("Trained classifier loaded successfully.")

        elif train_path.exists():
            print("Model not found. Training classifier...")

            model = train_classifier(
                str(train_path),
                str(model_file)
            )

            print("Classifier trained successfully.")

        else:
            print("Model and training data not found.")

    except Exception as error:
        print(f"Model unavailable: {error}")
        print("Complaints will be sent for human review.")

    results = []
    review_queue = []

    for complaint in complaints:

        result = process_complaint(
            complaint,
            model,
            confidence_threshold
        )

        results.append(result)

        if result["needs_human"]:
            review_queue.append(result)

    # Save all complaint results.
    write_jsonl(results, output_path, required_fields_only=True)

    # Save only complaints requiring human attention.
    write_jsonl(review_queue, review_path)

    elapsed = time.perf_counter() - start_time

    total = len(results)
    review_count = len(review_queue)
    automatic_count = total - review_count

    print("\n--- NoorPay Triage Results ---")
    print(f"Complaints processed: {total}")
    print(f"Sent to human review: {review_count}")
    print(f"Automatically processed: {automatic_count}")
    print(f"Processing time: {elapsed:.3f} seconds")
    print(f"Results saved to: {output_path}")
    print(f"Review queue saved to: {review_path}")

    return results


# --------------------------------------------------
# 8. BACKWARDS-COMPATIBLE FUNCTION
# --------------------------------------------------

def process_complaints(
    input_path,
    output_path="results.jsonl",
    confidence_threshold=DEFAULT_CONFIDENCE_THRESHOLD
):

    return run_pipeline(
        input_path=input_path,
        output_path=output_path,
        review_path="review_queue.jsonl",
        confidence_threshold=confidence_threshold
    )


# --------------------------------------------------
# 9. COMMAND-LINE INTERFACE
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="NoorPay Complaint Triage Pipeline"
    )

    parser.add_argument(
        "input",
        help="Input JSONL complaints file"
    )

    parser.add_argument(
        "--output",
        default="results.jsonl"
    )

    parser.add_argument(
        "--review",
        default="review_queue.jsonl"
    )

    parser.add_argument(
        "--model",
        default="noorpay_model.joblib"
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_CONFIDENCE_THRESHOLD
    )

    args = parser.parse_args()

    try:

        run_pipeline(
            input_path=args.input,
            output_path=args.output,
            review_path=args.review,
            model_path=args.model,
            confidence_threshold=args.threshold
        )

    except Exception as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()


