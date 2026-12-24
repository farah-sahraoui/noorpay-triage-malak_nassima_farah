"""Field extraction: amount, date and transaction id (empty when absent)."""
import re
from typing import Dict

CURRENCY = r"(?:dhs?|mad|dirhams?|usd|eur|dollars?|euros?|درهم|دراهم|\$|€|£)"
NUMBER = r"\d+(?:[.,]\d+)*"

# "500 dh" or "$100"
AMOUNT = re.compile(
    rf"(?<![\w.,]){NUMBER}\s*{CURRENCY}(?!\w)|[$€£]\s*{NUMBER}", re.IGNORECASE
)

MONTH = (
    r"(?:january|february|march|april|may|june|july|august|september|october"
    r"|november|december)"
)

# 12/12/2026, 2026-12-12, 12 december 2026, december 12
DATE = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
    rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}(?:\s+\d{{4}})?"
    rf"|{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?(?!\d)(?:,?\s+\d{{4}})?)\b",
    re.IGNORECASE,
)

# TX12345, TRX-98765, "transaction id: AB1234" (must contain a digit)
TRANSACTION_ID = re.compile(
    r"\b((?:TXN|TRX|TX)[-_]?\d[A-Z0-9]{3,})\b"
    r"|\btransaction\s*(?:id|number|ref(?:erence)?)\s*(?:is|:|#|=)?\s*"
    r"((?=[A-Z-]*\d)[A-Z0-9-]{4,})",
    re.IGNORECASE,
)


def extract_fields(text: str) -> Dict[str, str]:
    """Return amount, date and transaction_id. Call it on the masked text."""
    if not isinstance(text, str):
        text = ""
    amount = AMOUNT.search(text)
    date = DATE.search(text)
    transaction = TRANSACTION_ID.search(text)
    return {
        "amount": amount.group(0) if amount else "",
        "date": date.group(0) if date else "",
        "transaction_id": (transaction.group(1) or transaction.group(2)) if transaction else "",
    }


if __name__ == "__main__":
    print(extract_fields("I sent 500 dh on 12/12/2026, transaction id: TX48213."))
    print(extract_fields("My transfer failed."))
