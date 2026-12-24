
# NoorPay Complaint Triage Pipeline
# Routing rules based on the instructor's fixed taxonomy.
import json
from security import sanitize_complaint
from extraction import extract_fields
from pathlib import Path
from classifier import load_classifier, predict_complaint, train_classifier
CATEGORY_INTENTS = {
    "suspected_fraud": {
        "card_payment_not_recognised",
        "cash_withdrawal_not_recognised",
        "compromised_card",
        "direct_debit_payment_not_recognised",
        "lost_or_stolen_card",
        "lost_or_stolen_phone",
    },

    "transfer_problem": {
        "automatic_top_up",
        "balance_not_updated_after_bank_transfer",
        "balance_not_updated_after_cheque_or_cash_deposit",
        "beneficiary_not_allowed",
        "cancel_transfer",
        "declined_transfer",
        "failed_transfer",
        "pending_top_up",
        "pending_transfer",
        "receiving_money",
        "top_up_by_cash_or_cheque",
        "top_up_failed",
        "top_up_reverted",
        "topping_up_by_card",
        "transfer_into_account",
        "transfer_not_received_by_recipient",
        "transfer_timing",
        "verify_top_up",
    },

    "card_problem": {
        "activate_my_card",
        "apple_pay_or_google_pay",
        "card_about_to_expire",
        "card_acceptance",
        "card_arrival",
        "card_delivery_estimate",
        "card_linking",
        "card_not_working",
        "card_swallowed",
        "change_pin",
        "contactless_not_working",
        "declined_card_payment",
        "declined_cash_withdrawal",
        "get_disposable_virtual_card",
        "get_physical_card",
        "getting_spare_card",
        "getting_virtual_card",
        "order_physical_card",
        "pending_card_payment",
        "pending_cash_withdrawal",
        "pin_blocked",
        "reverted_card_payment",
        "virtual_card_not_working",
        "wrong_amount_of_cash_received",
    },

    "fee_dispute": {
        "card_payment_fee_charged",
        "card_payment_wrong_exchange_rate",
        "cash_withdrawal_charge",
        "exchange_charge",
        "extra_charge_on_statement",
        "refund_not_showing_up",
        "request_refund",
        "top_up_by_bank_transfer_charge",
        "top_up_by_card_charge",
        "transaction_charged_twice",
        "transfer_fee_charged",
        "wrong_exchange_rate_for_cash_withdrawal",
    },

    "account_access": {
        "edit_personal_details",
        "passcode_forgotten",
        "terminate_account",
        "unable_to_verify_identity",
        "verify_my_identity",
        "verify_source_of_funds",
        "why_verify_identity",
    },

    "other": {
        "age_limit",
        "atm_support",
        "country_support",
        "disposable_card_limits",
        "exchange_rate",
        "exchange_via_app",
        "fiat_currency_support",
        "supported_cards_and_currencies",
        "top_up_limits",
        "visa_or_mastercard",
    },
}

TEAM_ROUTING = {
    "transfer_problem": "payments",
    "card_problem": "cards",
    "fee_dispute": "billing",
    "account_access": "accounts",
    "suspected_fraud": "fraud",
    "other": "general",
}

HIGH_URGENCY_INTENTS = {
    "card_payment_not_recognised",
    "cash_withdrawal_not_recognised",
    "compromised_card",
    "direct_debit_payment_not_recognised",
    "lost_or_stolen_card",
    "lost_or_stolen_phone",
    "balance_not_updated_after_bank_transfer",
    "failed_transfer",
    "top_up_reverted",
    "transfer_not_received_by_recipient",
    "card_swallowed",
    "pin_blocked",
    "wrong_amount_of_cash_received",
    "transaction_charged_twice",
    "passcode_forgotten",
}

LOW_URGENCY_INTENTS = {
    "automatic_top_up",
    "top_up_by_cash_or_cheque",
    "topping_up_by_card",
    "transfer_timing",
    "apple_pay_or_google_pay",
    "card_about_to_expire",
    "card_delivery_estimate",
    "get_disposable_virtual_card",
    "get_physical_card",
    "getting_spare_card",
    "getting_virtual_card",
    "order_physical_card",
    "why_verify_identity",
    "age_limit",
    "atm_support",
    "country_support",
    "disposable_card_limits",
    "exchange_rate",
    "exchange_via_app",
    "fiat_currency_support",
    "supported_cards_and_currencies",
    "top_up_limits",
    "visa_or_mastercard",
}


def read_complaints(input_path):
    """Read and sanitize complaints from a JSONL file."""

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
                original_text = complaint.get("text", "")

                invalid = not isinstance(original_text, str)

                if invalid:
                    original_text = ""

                security_result = sanitize_complaint(original_text)
                clean_text = security_result["text"]

                extracted = extract_fields(clean_text)

                complaints.append({
                    "id": str(complaint_id),
                    "text": clean_text,
                    "amount": extracted["amount"],
                    "date": extracted["date"],
                    "transaction_id": extracted["transaction_id"],
                    "_invalid": invalid or "text" not in complaint,
                    "_hidden_instruction_detected":
                        security_result["hidden_instruction_detected"],
                    "_sensitive_data_masked":
                        security_result["sensitive_data_masked"]
                })

            except Exception as error:
                print(f"Error processing line {line_number}: {error}")

                complaints.append({
                    "id": f"line_{line_number}",
                    "text": "",
                    "amount": "",
                    "date": "",
                    "transaction_id": "",
                    "_invalid": True,
                    "_hidden_instruction_detected": False,
                    "_sensitive_data_masked": False
                })

    return complaints


def get_category(intent):
    """Find the category corresponding to an intent."""

    for category, intents in CATEGORY_INTENTS.items():
        if intent in intents:
            return category

    return None


def get_urgency(intent, category):
    """Apply the instructor's urgency rules."""

    if category == "suspected_fraud":
        return "high"

    if intent in HIGH_URGENCY_INTENTS:
        return "high"

    if intent in LOW_URGENCY_INTENTS:
        return "low"

    return "normal"



def route_prediction(prediction, confidence_threshold, force_human=False):
    """Convert classifier prediction into safe routing information."""

    intent = prediction.get("intent", "unknown")
    confidence = prediction.get("confidence", 0.0)

    if not isinstance(confidence, (int, float)):
        confidence = 0.0

    confidence = max(0.0, min(1.0, confidence))

    category = get_category(intent)

    # Unknown intents must be reviewed by a human.
    if category is None:
        return {
            "intent": intent,
            "category": "other",
            "urgency": "normal",
            "team": "general",
            "confidence": confidence,
            "needs_human": True
        }

    urgency = get_urgency(intent, category)
    team = TEAM_ROUTING[category]

    # Fraud must always be routed to the fraud team with high urgency.
    if category == "suspected_fraud":
        urgency = "high"
        team = "fraud"

    needs_human = (
        force_human
        or bool(prediction.get("needs_human", False))
        or confidence < confidence_threshold
    )

    return {
        "intent": intent,
        "category": category,
        "urgency": urgency,
        "team": team,
        "confidence": confidence,
        "needs_human": needs_human
    }

def build_output_record(complaint, prediction, confidence_threshold):
    """Build the final output record for one complaint."""

    force_human = (
        complaint.get("_invalid", False)
        or complaint.get("_hidden_instruction_detected", False)
        or not complaint.get("text", "").strip()
    )

    routing = route_prediction(
        prediction,
        confidence_threshold,
        force_human=force_human
    )

    intent = routing["intent"]

    if intent == "unknown":
        summary = "The complaint requires further review."
    else:
        summary = (
            "The customer reports: "
            + intent.replace("_", " ")
            + "."
        )

    return {
        "id": complaint["id"],
        "category": routing["category"],
        "urgency": routing["urgency"],
        "amount": complaint.get("amount", ""),
        "date": complaint.get("date", ""),
        "transaction_id": complaint.get("transaction_id", ""),
        "team": routing["team"],
        "summary": summary,
        "confidence": routing["confidence"],
        "needs_human": routing["needs_human"]
    }
def write_results(records, output_path="results.jsonl"):
    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")




def process_complaints(input_path, output_path, confidence_threshold=0.20):
    """Process complaints using the trained ML classifier."""

    complaints = read_complaints(input_path)
    results = []

    project_dir = Path(__file__).resolve().parent
    model_path = project_dir / "noorpay_model.joblib"
    train_path = project_dir / "data" / "train.jsonl"

    model = None

    try:
        if model_path.exists():
            model = load_classifier(str(model_path))
            print("Trained classifier loaded successfully.")
        else:
            print("Model not found. Training using train.jsonl...")
            model = train_classifier(str(train_path), str(model_path))
            print("Classifier trained successfully.")

    except Exception as error:
        print(f"Could not load or train classifier: {error}")

    for complaint in complaints:

        if model is None or not complaint["text"].strip():
            prediction = {
                "intent": "unknown",
                "confidence": 0.0,
                "needs_human": True
            }
        else:
            try:
                prediction = predict_complaint(model, complaint["text"])
            except Exception as error:
                print(
                    f"Prediction failed for complaint "
                    f"{complaint['id']}: {error}"
                )
                prediction = {
                    "intent": "unknown",
                    "confidence": 0.0,
                    "needs_human": True
                }

        result = build_output_record(
            complaint,
            prediction,
            confidence_threshold
        )

        results.append(result)

    write_results(results, output_path)
    print(f"Processed {len(results)} complaints.")
