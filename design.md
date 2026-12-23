# NoorPay Complaint Triage Pipeline
## System Design Document

**Course:** Master 1 AICE – AI System Design
**Institution:** FST Marrakech – Université Cadi Ayyad
**Team:** Farah, Nassima and Malak

---

## 1. Objectives

### Business objective

The objective is to automate the classification, prioritization and routing of incoming NoorPay customer complaints. The system must reduce manual workload while ensuring that urgent cases, especially suspected fraud, are identified and directed to the appropriate team.

The pipeline processes complaints in batches and generates one structured output record for every input complaint.

### Evaluation metrics

We will evaluate the system using:

- **Macro F1-score:** Main classification metric, measured separately for English and Darija to avoid hiding differences between the two languages.
- **Fraud recall:** Measures how many actual fraud complaints are correctly identified. This is a critical safety metric.
- **Category accuracy:** Measures classification performance for each of the six required categories.
- **Urgency accuracy:** Measures whether urgency levels are assigned correctly.
- **Human-review rate:** Measures the proportion of complaints that require manual verification.
- **Processing latency:** Measures p50 and p95 processing time.

### Costliest error

The most costly error is a **false negative in fraud detection**: failing to identify a fraudulent activity could delay investigation and expose customers to financial loss.

Therefore, fraud recall and safe escalation are more important than maximizing automation at all costs.

---

## 2. Complexity Ladder: Choosing the Right AI Approach

We considered four levels of complexity:

| Approach | Advantages | Limitations |
|---|---|---|
| Keyword-based rules | Simple, fast, transparent and inexpensive | Cannot reliably understand context, spelling variations or complex Darija expressions |
| Traditional machine learning | Learns patterns from labelled examples; efficient and measurable | Depends on training data quality and may struggle with unseen expressions |
| Single LLM call | Can understand context and mixed-language messages | Higher cost, external data exposure risks and less predictable outputs |
| Agent-based system | Can coordinate multiple tasks and tools | Unnecessary complexity for a predefined batch-classification problem |

### Selected approach

We choose a **supervised machine-learning classifier using TF-IDF and Logistic Regression**, supported by a keyword-based baseline and fallback mechanism.

The classifier will predict one of the 77 detailed intents. The predicted intent will then be mapped to the required category, urgency and destination team using the fixed `taxonomy.md`.

The confidence threshold will be selected through validation on the training data only. We will not tune it using the development or hidden test set.

This approach provides a practical balance between classification quality, processing speed, explainability, privacy and implementation complexity. An LLM or autonomous agent would add cost and complexity without being necessary for this task.

---

## 3. Model Deployment and Data Privacy

### Deployment choice: Self-hosted model

We choose a local model implemented with Python and Scikit-learn rather than an external AI API.

The proposed model uses:

- **TF-IDF:** Converts complaint text into numerical features.
- **Logistic Regression:** Predicts the detailed complaint intent and provides class probabilities.
- **Keyword baseline:** Provides a simple reference for evaluating the machine-learning model and a controlled fallback.

### Justification

- **Cost:** No recurring external API charges are required for inference.
- **Performance:** A lightweight model is suitable for processing short complaints on a laptop.
- **Privacy:** Complaint text can remain within the controlled processing environment.
- **Reliability:** The system does not depend on an external API or internet connection for normal classification.
- **Control:** The team manages preprocessing, training, inference and model updates.

### Data protection

Complaints may contain sensitive information. We will apply data-minimization and privacy-by-design principles, taking Moroccan Law 09-08 into account.

The pipeline will:

1. Detect and mask PINs, card numbers and SMS verification codes before storing outputs or logs.
2. Avoid storing unnecessary personal information.
3. Never expose unmasked sensitive values in the review queue.
4. Restrict access to complaint records and generated outputs.
5. Avoid sending complaint data to external AI services.

These safeguards support responsible handling of personal data; actual legal compliance would also require appropriate organizational and legal controls.

---

## 4. System Architecture

The system is organized into independent modules so that each stage can be tested and maintained separately.

### Main components

1. **Input ingestion and validation:** Reads the JSONL file, validates each record and preserves its original complaint ID.
2. **Preprocessing and privacy guardrails:** Normalizes text where appropriate and detects sensitive values. Sensitive information is masked before persistence and logging.
3. **Classification engine:** Uses the trained TF-IDF and Logistic Regression model to predict the detailed intent. A keyword-based fallback is available if classification fails.
4. **Taxonomy mapping:** Maps the predicted intent to one of the six fixed categories, the corresponding urgency and the correct team.
5. **Fraud safety rules:** Enforces the rule that every complaint classified as `suspected_fraud` must be assigned to the `fraud` team with `high` urgency.
6. **Confidence and human-review decision:** Sends uncertain cases to human review rather than relying on automatic routing.
7. **Output generation:** Produces the required `results.jsonl` file with one valid record per input complaint.
8. **Monitoring and observability:** Tracks classification quality, processing time, fallback usage and review workload.

### Architecture diagram

```mermaid
flowchart TD
    A["complaints.jsonl"] --> B["Input validation"]
    B --> C["Text preprocessing and privacy guardrails"]
    C --> D["TF-IDF + Logistic Regression"]
    D --> E{"Model available?"}
    E -->|Yes| F["Predicted intent and confidence"]
    E -->|No / failure| G["Keyword fallback"]
    F --> H["Fixed taxonomy mapping"]
    G --> H
    H --> I["Category, urgency and team"]
    I --> J["Fraud safety rules"]
    J --> K{"Human review required?"}
    K -->|Yes| L["Explainable review queue"]
    K -->|No| M["Automatic routing"]
    L --> N["Output validation"]
    M --> N
    N --> O["results.jsonl"]
    L --> P["review_queue.jsonl"]
    O --> Q["Monitoring and metrics"]
    P --> Q
```

### Additional feature: Explainable Risk & Fraud Command Center

To go beyond basic classification, we propose an **Explainable Risk & Fraud Command Center**.

The goal is not simply to send uncertain complaints to a human. It is to help the human reviewer understand which cases deserve attention first and why.

The required `results.jsonl` format will remain unchanged. The additional feature will generate a separate file named `review_queue.jsonl`.

Each review item will contain:

- Complaint ID.
- Review priority: `critical`, `high` or `normal`.
- Predicted category.
- Model confidence.
- Reason codes explaining why the case was escalated.
- Suggested action for the human reviewer.

Possible reason codes include:

- `SUSPECTED_FRAUD`
- `LOW_CONFIDENCE`
- `FALLBACK_USED`
- `SENSITIVE_DATA_MASKED`

A reason code will only be included when the corresponding condition is actually detected by the pipeline.

Suspected fraud receives the highest review priority. Other uncertain cases are prioritized according to their urgency and review reason.

The review queue will contain masked information only. It will not store the original unmasked complaint text.

**Why this feature matters:** It makes the system more transparent and operationally useful. Instead of receiving a list of uncertain predictions, a human reviewer receives an organized queue with clear reasons for escalation.

---

## 5. Serving Strategy

### Batch processing

We choose batch processing because the assignment requires the system to read a JSONL file and generate structured results.

In a production scenario, NoorPay could process incoming complaints in batches every minute.

### Fraud response target

Our proposed operational target is to make suspected fraud complaints available to the fraud team within **five minutes** of receipt.

Fraud cases must not wait behind ordinary complaints in the review queue. They receive the highest review priority.

The system must also satisfy the assignment's performance requirement: processing approximately 220 complaints in less than 10 minutes on a laptop.

---

## 6. Failure Plan and Reliability

The pipeline must continue processing even when it encounters unexpected messages or technical problems.

| Failure scenario | System response |
|---|---|
| Missing or malformed input fields | Apply safe defaults, preserve the ID when available and generate a valid output record |
| Unknown or off-topic complaint | Assign the appropriate fallback category according to the fixed taxonomy and request human review when uncertain |
| Low classification confidence | Set `needs_human` to `true` |
| Suspected fraud | Force the `fraud` team and `high` urgency |
| Classifier unavailable or prediction fails | Use the keyword fallback and flag the result for human verification |
| Processing timeout | Stop waiting for the failed operation, use the fallback mechanism and flag the case for review |
| Hidden instructions in complaint text | Treat complaint content as untrusted data; never allow it to modify classification policies, urgency rules or routing rules |
| Sensitive information detected | Mask PINs, card numbers and SMS codes before storing results or logs |

### Reliability principles

- Every input complaint must produce one valid output record.
- A classification failure must never silently become a confident automatic decision.
- The human-review mechanism acts as a safety layer for uncertain predictions.
- Deterministic business rules take precedence over model predictions.
- The pipeline must not expose sensitive values in stored outputs or logs.

---

## 7. Monitoring and Expected Drift

Monitoring is necessary to detect performance degradation and maintain reliable routing over time.

### Metrics to monitor

| Metric | Purpose |
|---|---|
| Macro F1 – English | Track classification quality for English complaints |
| Macro F1 – Darija | Track classification quality for Darija complaints |
| Fraud recall | Detect missed suspected-fraud cases |
| Category and urgency accuracy | Check routing and prioritization quality |
| Human-review rate | Monitor the workload transferred to human reviewers |
| Confidence distribution | Detect an increase in uncertain predictions |
| Fallback usage | Identify model or data problems |
| Latency p50 and p95 | Monitor processing performance |
| Estimated cost per 1,000 complaints | Track operational efficiency |

In production, a sample of reviewed complaints can be labelled by human agents and used for periodic evaluation. Daily monitoring can track confidence, category distribution, review rates and processing latency.

### Expected data drift

We expect several types of drift:

- **Language drift:** Customers may introduce new Darija expressions, spelling variations or mixed Arabic, French and English messages.
- **Category drift:** The frequency of complaint categories may change over time.
- **Service drift:** NoorPay may introduce new services, payment methods or features, generating complaints that were not represented in the original training data.
- **Fraud-pattern drift:** Fraud-related language and complaint patterns may evolve.

When drift is detected, we will investigate the affected cases, obtain reliable new labels and evaluate an updated model before deploying it. Retraining will not be performed automatically without validation.

---

## Design Principles and Scope

The system follows five central principles:

1. **Safety first:** Suspected fraud receives mandatory high urgency and fraud-team routing.
2. **Human oversight:** Uncertain predictions are escalated instead of being automatically trusted.
3. **Privacy by design:** Sensitive information is masked before storage and logging.
4. **Explainability:** The additional review queue provides clear reasons and priorities for human intervention.
5. **Measurable performance:** Every major design decision will be evaluated using the development data and documented results.

The Explainable Risk & Fraud Command Center is an additional feature built around the required pipeline. It does not replace any mandatory assignment component or modify the required output schema.