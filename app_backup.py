
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NoorPay Customer Support",
    page_icon="💳",
    layout="centered"
)

PROJECT_DIR = Path(__file__).resolve().parent
TRIAGE_FILE = PROJECT_DIR / "triage.py"


# --------------------------------------------------
# RUN THE EXISTING TRIAGE PIPELINE
# --------------------------------------------------

def run_complaint(complaint_text):

    with tempfile.TemporaryDirectory() as temp_dir:

        temp_path = Path(temp_dir)

        input_path = temp_path / "complaint.jsonl"
        output_path = temp_path / "results.jsonl"
        review_path = temp_path / "review.jsonl"

        # Create one JSONL record for the existing pipeline.
        complaint = {
            "id": "customer_complaint_001",
            "text": complaint_text
        }

        with open(input_path, "w", encoding="utf-8") as file:
            file.write(json.dumps(complaint, ensure_ascii=False) + "\n")

        command = [
            sys.executable,
            str(TRIAGE_FILE),
            str(input_path),
            "--output",
            str(output_path),
            "--review",
            str(review_path)
        ]

        result = subprocess.run(
            command,
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr or result.stdout or "Triage failed."
            )

        if not output_path.exists():
            raise RuntimeError("The pipeline did not create an output file.")

        with open(output_path, "r", encoding="utf-8") as file:
            results = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        if not results:
            raise RuntimeError("The pipeline returned no results.")

        return results[0]


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("💳 NoorPay")
st.subheader("Customer Support Center")

st.write(
    "We're here to help. Describe your problem below, "
    "and our intelligent system will direct your complaint "
    "to the appropriate support team."
)

st.divider()


# --------------------------------------------------
# COMPLAINT FORM
# --------------------------------------------------

st.header("Submit a complaint")

with st.form("complaint_form"):

    complaint_text = st.text_area(
        "Describe your problem",
        placeholder=(
            "Example: I made a payment of 250 MAD, "
            "but the money was deducted and the recipient "
            "didn't receive it."
        ),
        height=160
    )

    submitted = st.form_submit_button(
        "Submit complaint",
        type="primary",
        use_container_width=True
    )


# --------------------------------------------------
# PROCESS COMPLAINT
# --------------------------------------------------

if submitted:

    if not complaint_text.strip():

        st.warning("Please describe your complaint first.")

    elif not TRIAGE_FILE.exists():

        st.error("triage.py was not found in the project folder.")

    else:

        try:

            with st.spinner("Analyzing your complaint..."):

                result = run_complaint(complaint_text.strip())

            st.session_state["complaint_result"] = result

            st.success("Your complaint has been analyzed!")

        except Exception as error:

            st.error(f"An error occurred: {error}")


# --------------------------------------------------
# DISPLAY RESULT
# --------------------------------------------------

if "complaint_result" in st.session_state:

    result = st.session_state["complaint_result"]

    st.divider()

    st.header("Complaint analysis")

    # Main information
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Category",
            str(result.get("category", "Unknown")).replace("_", " ").title()
        )

    with col2:
        st.metric(
            "Urgency",
            str(result.get("urgency", "Unknown")).title()
        )

    st.subheader("Routing information")

    st.write(
        "**Assigned team:**",
        str(result.get("team", "Unknown")).replace("_", " ").title()
    )

    st.write(
        "**Predicted intent:**",
        str(result.get("intent", "Unknown")).replace("_", " ").title()
    )

    confidence = result.get("confidence")

    if isinstance(confidence, (int, float)):
        st.write(f"**Confidence:** {confidence:.2%}")

    st.subheader("Review status")

    if result.get("needs_human", False):

        st.warning(
            "This complaint requires human review "
            "before it can be handled."
        )

    else:

        st.success(
            "This complaint passed the automatic triage checks."
        )

    if result.get("review_reasons"):

        st.write("**Reasons for review:**")

        for reason in result["review_reasons"]:
            st.write(f"- {reason.replace('_', ' ').title()}")

    st.subheader("Additional information")

    col1, col2, col3 = st.columns(3)

    col1.write("**Amount**")
    col1.write(result.get("amount") or "Not provided")

    col2.write("**Date**")
    col2.write(result.get("date") or "Not provided")

    col3.write("**Transaction ID**")
    col3.write(result.get("transaction_id") or "Not provided")

    if result.get("summary"):
        st.subheader("Complaint summary")
        st.write(result["summary"])

    with st.expander("View complete technical result"):
        st.json(result)

    st.caption(
        "This is an automated triage result, not a final resolution "
        "of your complaint."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "NoorPay Complaint Triage System | "
    "AI-powered complaint classification and routing"
)

