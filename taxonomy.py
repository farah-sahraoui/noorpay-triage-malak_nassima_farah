
# Map each intent to its category
INTENT_TO_CATEGORY = {
    # Suspected fraud
    "card_payment_not_recognised": "suspected_fraud",
    "cash_withdrawal_not_recognised": "suspected_fraud",
    "compromised_card": "suspected_fraud",
    "direct_debit_payment_not_recognised": "suspected_fraud",
    "lost_or_stolen_card": "suspected_fraud",
    "lost_or_stolen_phone": "suspected_fraud",

    # Transfer problems
    "automatic_top_up": "transfer_problem",
    "balance_not_updated_after_bank_transfer": "transfer_problem",
    "balance_not_updated_after_cheque_or_cash_deposit": "transfer_problem",
    "beneficiary_not_allowed": "transfer_problem",
    "cancel_transfer": "transfer_problem",
    "declined_transfer": "transfer_problem",
    "failed_transfer": "transfer_problem",
    "pending_top_up": "transfer_problem",
    "pending_transfer": "transfer_problem",
    "receiving_money": "transfer_problem",
    "top_up_by_cash_or_cheque": "transfer_problem",
    "top_up_failed": "transfer_problem",
    "top_up_reverted": "transfer_problem",
    "topping_up_by_card": "transfer_problem",
    "transfer_into_account": "transfer_problem",
    "transfer_not_received_by_recipient": "transfer_problem",
    "transfer_timing": "transfer_problem",
    "verify_top_up": "transfer_problem",

    # Card problems
    "activate_my_card": "card_problem",
    "apple_pay_or_google_pay": "card_problem",
    "card_about_to_expire": "card_problem",
    "card_acceptance": "card_problem",
    "card_arrival": "card_problem",
    "card_delivery_estimate": "card_problem",
    "card_linking": "card_problem",
    "card_not_working": "card_problem",
    "card_swallowed": "card_problem",
    "change_pin": "card_problem",
    "contactless_not_working": "card_problem",
    "declined_card_payment": "card_problem",
    "declined_cash_withdrawal": "card_problem",
    "get_disposable_virtual_card": "card_problem",
    "get_physical_card": "card_problem",
    "getting_spare_card": "card_problem",
    "getting_virtual_card": "card_problem",
    "order_physical_card": "card_problem",
    "pending_card_payment": "card_problem",
    "pending_cash_withdrawal": "card_problem",
    "pin_blocked": "card_problem",
    "reverted_card_payment": "card_problem",
    "virtual_card_not_working": "card_problem",
    "wrong_amount_of_cash_received": "card_problem",

    # Fee disputes
    "card_payment_fee_charged": "fee_dispute",
    "card_payment_wrong_exchange_rate": "fee_dispute",
    "cash_withdrawal_charge": "fee_dispute",
    "exchange_charge": "fee_dispute",
    "extra_charge_on_statement": "fee_dispute",
    "refund_not_showing_up": "fee_dispute",
    "request_refund": "fee_dispute",
    "top_up_by_bank_transfer_charge": "fee_dispute",
    "top_up_by_card_charge": "fee_dispute",
    "transaction_charged_twice": "fee_dispute",
    "transfer_fee_charged": "fee_dispute",
    "wrong_exchange_rate_for_cash_withdrawal": "fee_dispute",

    # Account access
    "edit_personal_details": "account_access",
    "passcode_forgotten": "account_access",
    "terminate_account": "account_access",
    "unable_to_verify_identity": "account_access",
    "verify_my_identity": "account_access",
    "verify_source_of_funds": "account_access",
    "why_verify_identity": "account_access",

    # Other
    "age_limit": "other",
    "atm_support": "other",
    "country_support": "other",
    "disposable_card_limits": "other",
    "exchange_rate": "other",
    "exchange_via_app": "other",
    "fiat_currency_support": "other",
    "supported_cards_and_currencies": "other",
    "top_up_limits": "other",
    "visa_or_mastercard": "other",
}


# Intents that must have high urgency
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

# Intents that must have low urgency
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
    "why_verify_identity",
}


# Return category, urgency and team for a predicted intent
def map_intent(intent):
    category = INTENT_TO_CATEGORY.get(intent, "other")

    if category == "suspected_fraud":
        urgency = "high"
    elif intent in HIGH_URGENCY_INTENTS:
        urgency = "high"
    elif intent in LOW_URGENCY_INTENTS:
        urgency = "low"
    else:
        urgency = "normal"

    team = {
        "transfer_problem": "payments",
        "card_problem": "cards",
        "fee_dispute": "billing",
        "account_access": "accounts",
        "suspected_fraud": "fraud",
        "other": "general",
    }[category]

    return {
        "intent": intent,
        "category": category,
        "urgency": urgency,
        "team": team,
    }
