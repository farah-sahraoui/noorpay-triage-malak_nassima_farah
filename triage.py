
# NoorPay Complaint Triage Pipeline
# Routing rules based on the instructor's fixed taxonomy.
import json
import re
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
    """Read complaints from a JSONL file safely."""

    complaints = []

    with open(input_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                complaint = json.loads(line)

                if not isinstance(complaint, dict):
                    raise ValueError("Complaint must be a JSON object")

                complaint_id = complaint.get("id", f"line_{line_number}")
                complaint_text = complaint.get("text", "")

                if not isinstance(complaint_text, str):
                    complaint_text = ""

                # Mask sensitive information before storing the complaint.
                complaint_text = mask_sensitive_data(complaint_text)

                complaints.append({
                    "id": str(complaint_id),
                    "text": complaint_text,
                    "_invalid": "text" not in complaint
                })

            except (json.JSONDecodeError, ValueError):
                complaints.append({
                    "id": f"line_{line_number}",
                    "text": "",
                    "_invalid": True
                })

    return complaints


def mask_sensitive_data(text):
    """Mask PINs, card numbers and SMS verification codes."""

    # Mask PIN values
    text = re.sub(
        r'(?i)\b(pin|code pin)\s*(?:is|:|=)?\s*\d{4,6}\b',
        r'\1: [MASKED]',
        text
    )

    # Mask SMS and verification codes
    text = re.sub(
        r'(?i)\b(otp|sms code|verification code|security code)\s*(?:is|:|=)?\s*\d{4,8}\b',
        r'\1: [MASKED]',
        text
    )

    # Mask card numbers
    text = re.sub(
        r'\b(?:\d[ -]*?){13,19}\b',
        '[CARD NUMBER MASKED]',
        text
    )

    return text

def extract_information(text):
    """Extract amount, date and transaction ID from complaint text."""

    amount_match = re.search(
        r'\b\d+(?:[.,]\d{1,2})?\s*(?:MAD|DH|EUR|USD)\b',
        text,
        re.IGNORECASE
    )

    date_match = re.search(
        r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
        text
    )

    transaction_match = re.search(
        r'(?i)\b(?:transaction|transaction id|reference|ref)\s*(?:id)?\s*[:#=-]?\s*([A-Z0-9-]{5,})\b',
        text
    )

    return {
        "amount": amount_match.group(0) if amount_match else "",
        "date": date_match.group(0) if date_match else "",
        "transaction_id": transaction_match.group(1) if transaction_match else ""
    }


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


def route_prediction(prediction, confidence_threshold=0.60):
    """Convert classifier prediction into routing information."""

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
            "needs_human": True,
        }

    urgency = get_urgency(intent, category)
    team = TEAM_ROUTING[category]

    needs_human = (
    prediction.get("needs_human", False)
    or confidence < confidence_threshold
    )

    return {
        "intent": intent,
        "category": category,
        "urgency": urgency,
        "team": team,
        "confidence": confidence,
        "needs_human": needs_human,
    }