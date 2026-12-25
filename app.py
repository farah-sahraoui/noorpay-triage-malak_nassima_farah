import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
import altair as alt


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NoorPay | Operations Dashboard",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_DIR = Path(__file__).resolve().parent
TRIAGE_FILE = PROJECT_DIR / "triage.py"
MODEL_FILE = PROJECT_DIR / "noorpay_model.joblib"

RUNS_DIR = PROJECT_DIR / "app_data" / "runs"


# ============================================================
# DESIGN / CSS
# ============================================================

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: 'Aptos', 'Segoe UI', sans-serif;
    }

    .stApp {
        background-color: #F7F8F5;
        color: #183629;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    header[data-testid="stHeader"],
    header[data-testid="stHeader"] [data-testid="stToolbar"] {
        background: #F7F8F5 !important;
        color: #183629;
    }

    header[data-testid="stHeader"] {
        border-bottom: 1px solid #E2E8E1;
    }

    [data-testid="stSidebar"] {
        background-color: #123D2B;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 8px 10px;
        border-radius: 8px;
    }

    .brand {
        font-size: 25px;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 2px;
    }

    .brand-subtitle {
        color: #E8D7A9;
        font-size: 12px;
        margin-bottom: 30px;
    }

    .page-title {
        color: #123D2B;
        font-size: 27px;
        font-weight: 700;
        margin-bottom: 3px;
    }

    .page-subtitle {
        color: #718078;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #183629;
        font-size: 18px;
        font-weight: 700;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8E1;
        border-radius: 10px;
        padding: 18px 20px;
        min-height: 115px;
        box-shadow: 0 2px 8px rgba(18, 61, 43, 0.045);
    }

    .kpi-label {
        color: #718078;
        font-size: 13px;
        font-weight: 500;
    }

    .kpi-value {
        color: #123D2B;
        font-size: 28px;
        font-weight: 700;
        margin-top: 8px;
    }

    .info-card {
        background: #FFFFFF;
        border: 1px solid #E2E8E1;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .status-pill {
        display: inline-block;
        padding: 4px 9px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
    }

    .sidebar-footer {
        color: #E8D7A9;
        font-size: 11px;
        margin-top: 35px;
        border-top: 1px solid #2F6B50;
        padding-top: 15px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E2E8E1;
        border-radius: 10px;
        padding: 15px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E2E8E1;
        border-radius: 10px;
        overflow: hidden;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button[kind="primary"] {
        background-color: #1F5940;
        border-color: #1F5940;
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: #123D2B;
        border-color: #123D2B;
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #1F5940;
        border-left: 3px solid #D2B16D;
        border-radius: 6px;
    }

    /* Readable controls on the main light canvas. */
    [data-testid="stMain"] [data-testid="stWidgetLabel"],
    [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] {
        color: #183629;
    }

    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea,
    [data-testid="stMain"] [data-baseweb="select"] > div,
    [data-testid="stMain"] [data-baseweb="input"] > div,
    [data-testid="stMain"] [data-baseweb="textarea"] > div {
        background-color: #FFFFFF !important;
        color: #183629 !important;
        border-color: #C9D5CC !important;
    }

    [data-testid="stMain"] input::placeholder,
    [data-testid="stMain"] textarea::placeholder {
        color: #718078 !important;
        opacity: 1;
    }

    [role="listbox"], [role="option"] {
        background-color: #FFFFFF !important;
        color: #183629 !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        min-height: 42px;
        padding: 0.45rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        color: #183629;
        background: #FFFFFF;
        border: 1px solid #C9D5CC;
    }

    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
    hr { border-color: #E2E8E1; }

    div[data-testid="stFileUploaderDropzone"] {
        background: #FFFFFF;
        border: 1px dashed #AAB9AE;
        border-radius: 10px;
    }

    div[data-testid="stFileUploaderDropzone"] button {
        background: #1F5940 !important;
        color: #FFFFFF !important;
        border: 1px solid #1F5940 !important;
        border-radius: 7px;
    }

    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        background: #FFFFFF;
        border: 1px solid #E2E8E1;
        border-radius: 10px;
    }

    [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
        min-width: 0;
    }

    @media (max-width: 900px) {
        .block-container { padding: 1.25rem 1rem 2rem; }
        .page-title { font-size: 24px; }
        .kpi-value { font-size: 24px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA HELPERS
# ============================================================

def read_jsonl(file_path):
    """Read a JSONL file and return its valid records."""
    records = []

    if not file_path.exists():
        return records

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    return records


def write_jsonl(records, file_path):
    """Write records to a JSONL file."""
    with file_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_all_complaints():
    """Load the results saved by this dashboard."""
    all_records = []

    for result_file in sorted(RUNS_DIR.glob("*_results.jsonl")):
        records = read_jsonl(result_file)

        for record in records:
            record["_run_file"] = result_file.name
            all_records.append(record)

    return all_records


def load_all_reviews():
    """Load review records saved by this dashboard."""
    all_reviews = []

    for review_file in sorted(RUNS_DIR.glob("*_review.jsonl")):
        all_reviews.extend(read_jsonl(review_file))

    return all_reviews


def create_dataframe(records):
    """Create a dataframe using the pipeline's output fields."""
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    expected_columns = [
        "id",
        "category",
        "urgency",
        "amount",
        "date",
        "transaction_id",
        "team",
        "summary",
        "confidence",
        "needs_human",
    ]

    for column in expected_columns:
        if column not in df.columns:
            df[column] = None

    return df


def complaint_counts(frame, column, labels=None):
    """Build explicit chart label/count columns from dashboard records."""
    if frame.empty or column not in frame.columns:
        return pd.DataFrame(columns=["label", "count"])

    values = frame[column].fillna("Unknown").astype(str)
    counts = values.value_counts()
    if labels is not None:
        counts = counts.reindex(labels, fill_value=0)
    else:
        counts = counts.sort_values(ascending=False)

    return counts.rename_axis("label").reset_index(name="count")


def render_count_chart(data, title, label_title, highlights=(), order=None):
    """Render a responsive horizontal bar chart with explicit axes and labels."""
    if data.empty:
        st.info("No complaint records are available for this chart.")
        return

    chart_data = data.copy()
    chart_data["tone"] = chart_data["label"].map(
        lambda value: "highlight" if value in highlights else "primary"
    )
    max_count = max(1, int(chart_data["count"].max()))
    row_order = order or alt.SortField(field="count", order="descending")

    bars = (
        alt.Chart(chart_data)
        .mark_bar(cornerRadiusEnd=3, height=19)
        .encode(
            x=alt.X(
                "count:Q",
                title="Complaints",
                scale=alt.Scale(domain=[0, max_count * 1.2]),
                axis=alt.Axis(tickMinStep=1, grid=True),
            ),
            y=alt.Y("label:N", title=label_title, sort=row_order),
            color=alt.Color(
                "tone:N",
                scale=alt.Scale(
                    domain=["primary", "highlight"],
                    range=["#1F5940", "#D2B16D"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("label:N", title=label_title),
                alt.Tooltip("count:Q", title="Complaints", format="d"),
            ],
        )
    )
    value_labels = (
        alt.Chart(chart_data)
        .mark_text(align="left", baseline="middle", dx=5, color="#183629")
        .encode(
            x=alt.X(
                "count:Q",
                scale=alt.Scale(domain=[0, max_count * 1.2]),
            ),
            y=alt.Y("label:N", sort=row_order),
            text=alt.Text("count:Q", format="d"),
        )
    )
    chart = (
        alt.layer(bars, value_labels)
        .properties(title=title, height=max(150, min(36 * len(chart_data), 360)))
        .configure(background="#FFFFFF")
        .configure_view(fill="#FFFFFF", stroke="#E2E8E1")
        .configure_axis(
            labelColor="#718078",
            titleColor="#183629",
            labelFontSize=11,
            titleFontSize=12,
            labelLimit=170,
            labelPadding=6,
            titlePadding=10,
            gridColor="#EEF1ED",
            domainColor="#D9E1D9",
            tickColor="#D9E1D9",
        )
        .configure_title(color="#183629", fontSize=14, anchor="start", offset=10)
    )
    st.altair_chart(chart, use_container_width=True)


def render_confidence_histogram(values):
    """Render a confidence histogram with an explicit numeric x axis."""
    if values.empty:
        st.info("No numeric confidence scores are available.")
        return

    chart_data = pd.DataFrame({"confidence": values.astype(float)})
    chart = (
        alt.Chart(chart_data)
        .mark_bar(color="#1F5940", cornerRadiusEnd=2)
        .encode(
            x=alt.X(
                "confidence:Q",
                bin=alt.Bin(maxbins=10),
                title="Classification confidence",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".0%", grid=False),
            ),
            y=alt.Y("count():Q", title="Complaints", axis=alt.Axis(tickMinStep=1)),
            tooltip=[alt.Tooltip("count():Q", title="Complaints", format="d")],
        )
        .properties(title="Confidence distribution", height=230)
        .configure(background="#FFFFFF")
        .configure_view(fill="#FFFFFF", stroke="#E2E8E1")
        .configure_axis(
            labelColor="#718078",
            titleColor="#183629",
            labelFontSize=11,
            titleFontSize=12,
            labelLimit=170,
            labelPadding=6,
            titlePadding=10,
            gridColor="#EEF1ED",
            domainColor="#D9E1D9",
        )
        .configure_title(color="#183629", fontSize=14, anchor="start", offset=10)
    )
    st.altair_chart(chart, use_container_width=True)


# ============================================================
# PIPELINE INTEGRATION
# ============================================================

def process_jsonl_content(jsonl_content):
    """
    Execute the existing NoorPay triage pipeline.
    The original root results.jsonl and review_queue.jsonl
    files are not overwritten.
    """

    if not TRIAGE_FILE.exists():
        raise FileNotFoundError("triage.py was not found in the project folder.")

    # triage.py trains and saves a model when its configured file is missing.
    # Keep dashboard use read-only with respect to model training artifacts.
    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            "The trained NoorPay model is not available. Place the existing "
            "model file in the project folder before processing complaints."
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    with tempfile.TemporaryDirectory() as temp_directory:
        temp_dir = Path(temp_directory)

        input_file = temp_dir / "input.jsonl"
        output_file = temp_dir / "results.jsonl"
        review_file = temp_dir / "review.jsonl"

        input_file.write_text(jsonl_content, encoding="utf-8")

        command = [
            sys.executable,
            str(TRIAGE_FILE),
            str(input_file),
            "--output",
            str(output_file),
            "--review",
            str(review_file),
            "--model",
            str(MODEL_FILE),
        ]

        completed = subprocess.run(
            command,
            cwd=str(PROJECT_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )

        if completed.returncode != 0:
            raise RuntimeError("The triage pipeline could not complete this run.")

        if not output_file.exists():
            raise RuntimeError("The pipeline finished but did not create its results file.")

        results = read_jsonl(output_file)
        reviews = read_jsonl(review_file)

        if not results:
            raise RuntimeError("The pipeline did not return any complaint results.")

        saved_results = RUNS_DIR / f"{timestamp}_results.jsonl"
        saved_reviews = RUNS_DIR / f"{timestamp}_review.jsonl"
        RUNS_DIR.mkdir(parents=True, exist_ok=True)

        write_jsonl(results, saved_results)
        write_jsonl(reviews, saved_reviews)

        return results, reviews, completed.stdout


# ============================================================
# DISPLAY HELPERS
# ============================================================

def page_header(title, subtitle):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def kpi_card(label, value, icon=""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_complaint_details(record):
    """Display the fields returned by the actual pipeline."""
    st.markdown("#### Complaint details")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Complaint ID:**", record.get("id", "N/A"))
        st.write("**Category:**", record.get("category", "N/A"))
        st.write("**Intent:**", record.get("intent", "N/A"))
        st.write("**Assigned team:**", record.get("team", "N/A"))
        st.write("**Urgency:**", record.get("urgency", "N/A"))

    with col2:
        st.write("**Confidence:**", record.get("confidence", "N/A"))
        st.write("**Human review:**", record.get("needs_human", "N/A"))
        st.write("**Amount:**", record.get("amount", "N/A"))
        st.write("**Date:**", record.get("date", "N/A"))
        st.write("**Transaction ID:**", record.get("transaction_id", "N/A"))

    st.write("**Summary:**")
    st.write(record.get("summary", "No summary available."))

    if record.get("review_reasons"):
        st.write("**Review reasons:**")
        reasons = record["review_reasons"]

        if isinstance(reasons, list):
            for reason in reasons:
                st.write(f"- {reason}")
        else:
            st.write(reasons)

    with st.expander("Available pipeline fields"):
        st.json(record)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown('<div class="brand">NoorPay</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="brand-subtitle">COMPLAINT OPERATIONS PLATFORM</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        [
            "Overview",
            "Complaints",
            "Process Complaint",
            "Human Review",
            "Fraud & Security",
            "Model Performance",
        ],
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="sidebar-footer">
            <b>NoorPay Operations</b><br>
            Complaint Triage System<br><br>
            Internal dashboard
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# LOAD DASHBOARD DATA
# ============================================================

records = load_all_complaints()
reviews = load_all_reviews()
df = create_dataframe(records)

if not df.empty:
    df["needs_human"] = (
        df["needs_human"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    df["confidence_numeric"] = pd.to_numeric(
        df["confidence"],
        errors="coerce",
    )

    df["category"] = df["category"].fillna("unknown")
    df["urgency"] = df["urgency"].fillna("unknown")
    df["team"] = df["team"].fillna("unknown")


# ============================================================
# PAGE 1: OVERVIEW
# ============================================================

if selected_page == "Overview":

    page_header(
        "Operations Overview",
        "Monitor complaint activity, triage decisions, and operational priorities.",
    )

    if df.empty:
        st.info(
            "No complaints have been processed through this dashboard yet. "
            "Go to Process Complaint to submit your first complaint."
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            kpi_card("Total complaints", "0")
        with col2:
            kpi_card("Human review", "0")
        with col3:
            kpi_card("Suspected fraud", "0")
        with col4:
            kpi_card("High urgency", "0")

    else:
        total = len(df)
        human_review = int(df["needs_human"].sum())
        fraud = int((df["category"] == "suspected_fraud").sum())
        high_urgency = int(
            (df["urgency"].astype(str).str.lower() == "high").sum()
        )
        auto_processed = total - human_review

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            kpi_card("Total complaints", total)
        with col2:
            kpi_card("Auto-processed", auto_processed)
        with col3:
            kpi_card("Human review", human_review)
        with col4:
            kpi_card("Suspected fraud", fraud)
        with col5:
            kpi_card("High urgency", high_urgency)

        st.markdown('<div class="section-title">Complaint analytics</div>', unsafe_allow_html=True)

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            category_counts = complaint_counts(df, "category")
            render_count_chart(
                category_counts,
                "Complaints by category",
                "Category",
                highlights=("suspected_fraud",),
            )

        with chart_col2:
            urgency_data = df.copy()
            urgency_data["urgency_label"] = (
                urgency_data["urgency"].fillna("Unknown").astype(str).str.lower()
                .map({"high": "High", "normal": "Normal", "low": "Low"})
            )
            urgency_counts = complaint_counts(
                urgency_data,
                "urgency_label",
                labels=["High", "Normal", "Low"],
            )
            render_count_chart(
                urgency_counts,
                "Complaints by urgency",
                "Urgency",
                highlights=("Normal", "Low"),
                order=["High", "Normal", "Low"],
            )

        chart_col3, chart_col4 = st.columns(2)

        with chart_col3:
            team_counts = complaint_counts(df, "team")
            render_count_chart(
                team_counts,
                "Complaints by assigned team",
                "Assigned team",
                highlights=("fraud",),
            )

        with chart_col4:
            review_data = df.assign(
                review_status=df["needs_human"].map(
                    {True: "Requires review", False: "No review required"}
                )
            )
            review_counts = complaint_counts(
                review_data,
                "review_status",
                labels=["Requires review", "No review required"],
            )
            render_count_chart(
                review_counts,
                "Human review distribution",
                "Review status",
                highlights=("Requires review",),
                order=["Requires review", "No review required"],
            )

        st.markdown('<div class="section-title">Recent complaints</div>', unsafe_allow_html=True)

        display_columns = [
            "id",
            "category",
            "urgency",
            "team",
            "confidence",
            "needs_human",
        ]

        recent = df[display_columns].tail(10).iloc[::-1].copy()
        recent["needs_human"] = recent["needs_human"].map(
            {True: "Yes", False: "No"}
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# PAGE 2: COMPLAINTS
# ============================================================

elif selected_page == "Complaints":

    page_header(
        "Complaint Management",
        "Search, filter, and inspect complaints processed by the triage pipeline.",
    )

    if df.empty:
        st.info("There are no complaints yet. Process a complaint to populate this page.")

    else:
        search_text = st.text_input(
            "Search complaints",
            placeholder="Search by complaint ID, category, team, or summary...",
        )

        filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

        with filter_col1:
            categories = ["All"] + sorted(df["category"].astype(str).unique().tolist())
            selected_category = st.selectbox("Category", categories)

        with filter_col2:
            urgencies = ["All"] + sorted(df["urgency"].astype(str).unique().tolist())
            selected_urgency = st.selectbox("Urgency", urgencies)

        with filter_col3:
            review_filter = st.selectbox(
                "Human review",
                ["All", "Requires review", "Auto-processed"],
            )

        with filter_col4:
            teams = ["All"] + sorted(df["team"].astype(str).unique().tolist())
            selected_team = st.selectbox("Assigned team", teams)

        filtered = df.copy()

        if selected_category != "All":
            filtered = filtered[filtered["category"] == selected_category]

        if selected_urgency != "All":
            filtered = filtered[filtered["urgency"] == selected_urgency]

        if selected_team != "All":
            filtered = filtered[filtered["team"] == selected_team]

        if review_filter == "Requires review":
            filtered = filtered[filtered["needs_human"] == True]
        elif review_filter == "Auto-processed":
            filtered = filtered[filtered["needs_human"] == False]

        if search_text:
            search_columns = ["id", "category", "team", "summary", "intent"]
            search_mask = pd.Series(False, index=filtered.index)

            for column in search_columns:
                if column not in filtered.columns:
                    continue
                search_mask |= (
                    filtered[column]
                    .fillna("")
                    .astype(str)
                    .str.contains(search_text, case=False, na=False)
                )

            filtered = filtered[search_mask]

        st.caption(f"{len(filtered)} complaint(s) found.")

        table_columns = [
            "id",
            "category",
            "urgency",
            "team",
            "confidence",
            "needs_human",
        ]

        table = filtered[table_columns].copy()
        table["needs_human"] = table["needs_human"].map(
            {True: "Yes", False: "No"}
        )

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown('<div class="section-title">Complaint details</div>', unsafe_allow_html=True)

        if not filtered.empty:
            complaint_options = filtered["id"].astype(str).tolist()

            selected_id = st.selectbox(
                "Select a complaint",
                complaint_options,
            )

            selected_record = filtered[
                filtered["id"].astype(str) == selected_id
            ].iloc[0].to_dict()

            show_complaint_details(selected_record)


# ============================================================
# PAGE 3: PROCESS COMPLAINT
# ============================================================

elif selected_page == "Process Complaint":

    page_header(
        "Process Complaints",
        "Submit a complaint or upload a JSONL file to run the actual NoorPay triage pipeline.",
    )

    input_mode = st.radio(
        "Choose input type",
        ["Single complaint", "Batch JSONL upload"],
        horizontal=True,
    )

    if input_mode == "Single complaint":

        complaint_text = st.text_area(
            "Complaint message",
            height=180,
            placeholder=(
                "Example: I made a transfer yesterday, "
                "but the money has not arrived..."
            ),
        )

        if st.button("Run complaint triage", type="primary", use_container_width=True):

            if not complaint_text.strip():
                st.warning("Please enter a complaint before submitting.")

            else:
                complaint_record = {
                    "id": f"dashboard_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                    "text": complaint_text.strip(),
                }

                jsonl_content = json.dumps(
                    complaint_record,
                    ensure_ascii=False,
                )

                with st.spinner("Running the NoorPay triage pipeline..."):

                    try:
                        results, review_results, output = process_jsonl_content(
                            jsonl_content
                        )

                        st.session_state["last_results"] = results
                        st.session_state["last_reviews"] = review_results

                        st.success("Complaint processed successfully.")

                    except Exception as error:
                        st.error(f"Processing failed ({type(error).__name__}). Check that the trained model is available and the input is valid.")

    else:

        uploaded_file = st.file_uploader(
            "Upload a JSONL file",
            type=["jsonl", "txt"],
            help="Each line must contain one complaint as a JSON object.",
        )

        if uploaded_file is not None:
            st.caption(f"Selected file: {uploaded_file.name}")

            st.caption("Complaint text is sanitized by the NoorPay pipeline before it is stored in results.")

            if st.button("Process batch", type="primary", use_container_width=True):

                try:
                    content = uploaded_file.getvalue().decode("utf-8-sig")

                    # Validate JSONL before sending it to the pipeline.
                    valid_lines = [
                        line.strip()
                        for line in content.splitlines()
                        if line.strip()
                    ]

                    if not valid_lines:
                        st.warning("The uploaded file is empty.")
                    else:
                        for line_number, line in enumerate(valid_lines, start=1):
                            try:
                                complaint = json.loads(line)
                            except json.JSONDecodeError as error:
                                raise ValueError(
                                    f"Invalid JSON on line {line_number}: {error}"
                                )
                            if not isinstance(complaint, dict):
                                raise ValueError(f"Line {line_number} must contain a JSON object.")
                            if "text" not in complaint or not isinstance(complaint["text"], str):
                                raise ValueError(f"Line {line_number} must contain a string field named 'text'.")

                        with st.spinner("Processing complaints..."):
                            results, review_results, output = process_jsonl_content(
                                "\n".join(valid_lines)
                            )

                        st.session_state["last_results"] = results
                        st.session_state["last_reviews"] = review_results

                        st.success(
                            f"Batch processed successfully: {len(results)} complaint(s)."
                        )

                except ValueError as error:
                    st.error(f"Input validation failed: {error}")
                except Exception as error:
                    st.error(f"Batch processing failed ({type(error).__name__}). Check the JSONL input and trained model availability.")

    # Display the most recent processing result.
    if st.session_state.get("last_results"):

        st.markdown('<div class="section-title">Latest processing results</div>', unsafe_allow_html=True)

        latest_results = st.session_state["last_results"]
        latest_df = pd.DataFrame(latest_results)

        st.dataframe(
            latest_df,
            use_container_width=True,
            hide_index=True,
        )

        download_content = "\n".join(
            json.dumps(record, ensure_ascii=False)
            for record in latest_results
        )

        st.download_button(
            "Download results as JSONL",
            data=download_content,
            file_name="noorpay_results.jsonl",
            mime="application/json",
        )

        if st.session_state.get("last_reviews"):
            review_content = "\n".join(
                json.dumps(record, ensure_ascii=False)
                for record in st.session_state["last_reviews"]
            )

            st.download_button(
                "Download human review queue",
                data=review_content,
                file_name="noorpay_review_queue.jsonl",
                mime="application/json",
            )

        with st.expander("View detailed results"):
            for index, result in enumerate(latest_results, start=1):
                st.markdown(f"**Complaint {index}**")
                show_complaint_details(result)


# ============================================================
# PAGE 4: HUMAN REVIEW
# ============================================================

elif selected_page == "Human Review":

    page_header(
        "Human Review Queue",
        "Inspect complaints that the triage pipeline has flagged for human attention.",
    )

    if df.empty:
        st.info("No complaints have been processed yet.")

    else:
        review_df = create_dataframe(reviews)
        if review_df.empty:
            review_df = df[df["needs_human"] == True].copy()
        else:
            review_df["needs_human"] = True
            review_df["confidence_numeric"] = pd.to_numeric(
                review_df["confidence"], errors="coerce"
            )

        col1, col2 = st.columns(2)

        with col1:
            kpi_card("Complaints requiring review", len(review_df))

        with col2:
            average_confidence = review_df["confidence_numeric"].mean()

            confidence_display = (
                f"{average_confidence:.2%}"
                if pd.notna(average_confidence)
                else "N/A"
            )

            kpi_card("Average confidence", confidence_display)

        if review_df.empty:
            st.success("There are currently no complaints flagged for human review.")

        else:
            review_search = st.text_input(
                "Search review queue",
                placeholder="Complaint ID, category, team, summary, or review reason",
            )
            review_filter_col1, review_filter_col2 = st.columns(2)
            with review_filter_col1:
                review_urgencies = ["All"] + sorted(
                    review_df["urgency"].astype(str).unique().tolist()
                )
                selected_review_urgency = st.selectbox(
                    "Urgency", review_urgencies, key="review_urgency_filter"
                )
            with review_filter_col2:
                review_teams = ["All"] + sorted(
                    review_df["team"].astype(str).unique().tolist()
                )
                selected_review_team = st.selectbox(
                    "Assigned team", review_teams, key="review_team_filter"
                )

            if selected_review_urgency != "All":
                review_df = review_df[
                    review_df["urgency"].astype(str) == selected_review_urgency
                ]
            if selected_review_team != "All":
                review_df = review_df[
                    review_df["team"].astype(str) == selected_review_team
                ]
            if review_search:
                searchable_columns = [
                    column for column in
                    ("id", "category", "team", "summary", "review_reasons")
                    if column in review_df.columns
                ]
                search_mask = pd.Series(False, index=review_df.index)
                for column in searchable_columns:
                    search_mask |= review_df[column].fillna("").astype(str).str.contains(
                        review_search, case=False, na=False, regex=False
                    )
                review_df = review_df[search_mask]

            if review_df.empty:
                st.info("No review records match the selected filters.")
            else:
                st.markdown('<div class="section-title">Pending review records</div>', unsafe_allow_html=True)

                review_columns = [
                    "id",
                    "category",
                    "urgency",
                    "team",
                    "confidence",
                ]

                st.dataframe(
                    review_df[review_columns],
                    use_container_width=True,
                    hide_index=True,
                )

                selected_review_id = st.selectbox(
                    "Inspect a complaint",
                    review_df["id"].astype(str).tolist(),
                    key="review_complaint_select",
                )

                selected_review = review_df[
                    review_df["id"].astype(str) == selected_review_id
                ].iloc[0].to_dict()

                show_complaint_details(selected_review)

                st.info(
                    "This page displays the pipeline's human-review flags. "
                    "It does not mark complaints as resolved or change their review status."
                )


# ============================================================
# PAGE 5: FRAUD & SECURITY
# ============================================================

elif selected_page == "Fraud & Security":

    page_header(
        "Fraud & Security Monitoring",
        "Monitor complaints classified as suspected fraud and prioritize security-related cases.",
    )

    if df.empty:
        st.info("No complaint data is available yet.")

    else:
        fraud_df = df[
            df["category"].astype(str).str.lower() == "suspected_fraud"
        ].copy()

        high_priority_fraud = fraud_df[
            fraud_df["urgency"].astype(str).str.lower() == "high"
        ]

        col1, col2, col3 = st.columns(3)

        with col1:
            kpi_card("Suspected fraud cases", len(fraud_df))

        with col2:
            kpi_card("High urgency fraud", len(high_priority_fraud))

        with col3:
            kpi_card(
                "Flagged for human review",
                int(fraud_df["needs_human"].sum()) if not fraud_df.empty else 0,
            )

        st.markdown('<div class="section-title">Suspected fraud cases</div>', unsafe_allow_html=True)

        if fraud_df.empty:
            st.success("No suspected fraud complaints have been recorded in this dashboard.")

        else:
            fraud_columns = [
                "id",
                "category",
                "urgency",
                "team",
                "confidence",
                "needs_human",
                "summary",
            ]

            st.dataframe(
                fraud_df[fraud_columns],
                use_container_width=True,
                hide_index=True,
            )

            selected_fraud_id = st.selectbox(
                "Inspect fraud case",
                fraud_df["id"].astype(str).tolist(),
            )

            selected_fraud = fraud_df[
                fraud_df["id"].astype(str) == selected_fraud_id
            ].iloc[0].to_dict()

            enriched_review = next(
                (
                    record for record in reviews
                    if str(record.get("id")) == selected_fraud_id
                ),
                None,
            )
            if enriched_review:
                selected_fraud = enriched_review

            show_complaint_details(selected_fraud)

        st.markdown('<div class="section-title">Security principles</div>', unsafe_allow_html=True)

        st.markdown(
            """
            <div class="info-card">
                <b>Sensitive information protection</b><br>
                Sensitive authentication information should not be exposed in dashboard views.
            </div>
            <div class="info-card">
                <b>Fraud routing</b><br>
                Suspected fraud cases are routed to the fraud team by the existing triage logic.
            </div>
            <div class="info-card">
                <b>Human oversight</b><br>
                Complaints flagged for human review remain visible in the review queue.
            </div>
            """,
            unsafe_allow_html=True,
        )




# ============================================================
# PAGE 6: MODEL PERFORMANCE
# ============================================================

elif selected_page == "Model Performance":

    page_header(
        "Model Performance",
        "Evaluation results measured on the held-out development dataset.",
    )

    EVALUATION_FILE = PROJECT_DIR / "evaluation_results.json"

    if not EVALUATION_FILE.exists():
        st.error(
            "Evaluation results are missing. "
            "Run evaluate.py to generate evaluation_results.json."
        )

    else:
        try:
            with EVALUATION_FILE.open("r", encoding="utf-8") as file:
                evaluation = json.load(file)

            overall = evaluation.get("overall", {})
            info = evaluation.get("evaluation_info", {})

            # Overall model performance
            st.markdown(
                '<div class="section-title">Overall model performance</div>',
                unsafe_allow_html=True,
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Category accuracy", f"{overall.get('accuracy', 0):.2%}")

            with col2:
                st.metric("Macro F1", f"{overall.get('macro_f1', 0):.2%}")

            with col3:
                st.metric("Fraud recall", f"{overall.get('fraud_recall', 0):.2%}")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Macro precision", f"{overall.get('macro_precision', 0):.2%}")

            with col2:
                st.metric("Macro recall", f"{overall.get('macro_recall', 0):.2%}")

            with col3:
                st.metric("Weighted F1", f"{overall.get('weighted_f1', 0):.2%}")

            st.caption(
                f"Dataset: {info.get('dataset', 'data/dev.jsonl')} | "
                f"Evaluation examples: {overall.get('samples', info.get('total_examples', 0))} | "
                f"Model: {info.get('model', 'NoorPay classifier')}"
            )

            # Per-category results
            st.markdown(
                '<div class="section-title">Per-category performance</div>',
                unsafe_allow_html=True,
            )

            category_results = overall.get("per_category", {})

            if category_results:
                category_rows = []

                for category, metrics in category_results.items():
                    category_rows.append({
                        "Category": category.replace("_", " ").title(),
                        "Precision": metrics.get("precision", 0),
                        "Recall": metrics.get("recall", 0),
                        "F1 Score": metrics.get("f1", 0),
                        "Support": metrics.get("support", 0),
                    })

                category_df = pd.DataFrame(category_rows)

                st.dataframe(
                    category_df.style.format({
                        "Precision": "{:.2%}",
                        "Recall": "{:.2%}",
                        "F1 Score": "{:.2%}",
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

            # Language results
            st.markdown(
                '<div class="section-title">English vs Darija performance</div>',
                unsafe_allow_html=True,
            )

            language_results = evaluation.get("by_language", {})

            if language_results:
                language_rows = []

                for language, metrics in language_results.items():
                    language_rows.append({
                        "Language": language.upper(),
                        "Examples": metrics.get(
                            "samples", metrics.get("examples", 0)
                        ),
                        "Accuracy": metrics.get("accuracy", 0),
                        "Precision": metrics.get(
                            "macro_precision", metrics.get("precision", 0)
                        ),
                        "Recall": metrics.get(
                            "macro_recall", metrics.get("recall", 0)
                        ),
                        "Macro F1": metrics.get("macro_f1", 0),
                        "Fraud Recall": metrics.get("fraud_recall", 0),
                    })

                language_df = pd.DataFrame(language_rows)

                st.dataframe(
                    language_df.style.format({
                        "Accuracy": "{:.2%}",
                        "Precision": "{:.2%}",
                        "Recall": "{:.2%}",
                        "Macro F1": "{:.2%}",
                        "Fraud Recall": "{:.2%}",
                    }),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.warning(
                    "Language-specific results were not found in the JSON artifact."
                )

            # Confusion matrix
            st.markdown(
                '<div class="section-title">Confusion matrix</div>',
                unsafe_allow_html=True,
            )

            confusion = evaluation.get("confusion_matrix", {})

            labels = confusion.get("labels", [])
            matrix = confusion.get("actual_rows_predicted_columns", [])

            if labels and matrix:
                confusion_df = pd.DataFrame(
                    matrix,
                    index=labels,
                    columns=labels,
                )

                confusion_df.index.name = "Actual"
                confusion_df.columns.name = "Predicted"

                st.dataframe(
                    confusion_df,
                    use_container_width=True,
                )
            else:
                st.warning("The confusion matrix is empty or unavailable.")

            st.caption(
                "These metrics are calculated on the development dataset. "
                "Operational confidence scores are not accuracy measurements."
            )

        except Exception as error:
            st.error(f"Could not load evaluation results: {error}")




# ============================================================
# FOOTER
# ============================================================

st.markdown("---")
st.caption(
    "NoorPay Complaint Triage System | Internal Operations Dashboard"
)
