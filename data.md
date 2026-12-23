# Data exploration
 
## Messages per category and language
 
### train.jsonl (12,434 messages)
 
| Category | English | Darija | Total |
|---|---|---|---|
| card_problem | 2,764 | 884 | 3,648 |
| transfer_problem | 2,400 | 686 | 3,086 |
| fee_dispute | 1,808 | 449 | 2,257 |
| other | 1,116 | 355 | 1,471 |
| account_access | 743 | 243 | 986 |
| suspected_fraud | 767 | 219 | 986 |
| **Total** | **9,598** | **2,836** | **12,434** |
 
### dev.jsonl (601 messages)
 
| Category | English | Darija | Total |
|---|---|---|---|
| card_problem | 86 | 93 | 179 |
| transfer_problem | 75 | 73 | 148 |
| fee_dispute | 57 | 48 | 105 |
| other | 35 | 38 | 73 |
| account_access | 23 | 26 | 49 |
| suspected_fraud | 24 | 23 | 47 |
| **Total** | **300** | **301** | **601** |
 
## 5 labels we think are wrong (from train.jsonl)
 
| id | Message | Label | Our view |
|---|---|---|---|
| tr-09101 | "Hi, I am interested buying crypto currency but unable to purchase it through the application..." | transfer_problem | Buying crypto is not a transfer: `other` |
| tr-01732 | "واش تقدر تعاوني في هذا التبادل؟ كنحاول نحصل على الكريبتو و التطبيق ما يسمحش لي." | transfer_problem | Crypto exchange, not a transfer: `other` |
| tr-05228 | "كيفاش ماكاينش كريبتو فالتطبيق ديالك ؟" | transfer_problem | General question about the service: `other` |
| tr-04174 | "phone is at a hotel, can i still use app" | suspected_fraud | No loss or theft reported: `account_access` |
| tr-10636 | "الهاتف ديالي ماشي معايا حاليا، ولهذا ماغاديش نقدر ندخل على التطبيق." | suspected_fraud | The phone is only unavailable: `account_access` |
 
We did not change any label.
 
## What this means for the design
 
- **Imbalance:** cards and transfers are more than half of the data, fraud is about 8%. We report macro F1 and fraud recall, not only accuracy.
- **Languages:** Darija is about 23% of train but 50% of dev. We report English and Darija separately.
- **Close categories:** the word "card" appears in `card_problem` (card not working) and in `suspected_fraud` (lost or stolen card). A lost phone is `suspected_fraud`, while a forgotten passcode is `account_access`. Keyword rules alone are not enough.
- **Darija vs English:** Darija messages are shorter (median 7 words against 10), use Arabic script and include French loanwords written in Arabic letters. English keywords do not match them, and spelling varies, so we use character n-grams.
 