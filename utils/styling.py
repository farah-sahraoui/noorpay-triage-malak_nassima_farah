
import streamlit as st


def load_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background-color: #F5F7FA;
            color: #172B4D;
        }

        [data-testid="stSidebar"] {
            background-color: #101C33;
        }

        [data-testid="stSidebar"] * {
            color: #E7EDF7;
        }

        [data-testid="stSidebar"] .stRadio label {
            padding: 10px 12px;
            border-radius: 8px;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1450px;
        }

        .brand {
            font-size: 25px;
            font-weight: 700;
            color: #FFFFFF;
            padding: 12px 0 4px 0;
        }

        .brand-subtitle {
            color: #91A3BD;
            font-size: 12px;
            margin-bottom: 28px;
        }

        .page-eyebrow {
            color: #168F88;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        .page-title {
            font-size: 30px;
            font-weight: 700;
            color: #172B4D;
            margin-top: 5px;
        }

        .page-description {
            color: #718096;
            font-size: 14px;
            margin-bottom: 25px;
        }

        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E8EDF3;
            border-radius: 13px;
            padding: 20px;
            min-height: 125px;
            box-shadow: 0 2px 8px rgba(20, 40, 70, 0.03);
        }

        .kpi-label {
            color: #718096;
            font-size: 13px;
            font-weight: 500;
        }

        .kpi-value {
            color: #172B4D;
            font-size: 29px;
            font-weight: 700;
            margin-top: 10px;
        }

        .kpi-note {
            color: #718096;
            font-size: 11px;
            margin-top: 4px;
        }

        .section-title {
            color: #172B4D;
            font-size: 18px;
            font-weight: 700;
            margin: 22px 0 12px 0;
        }

        div[data-testid="stMetric"] {
            background: white;
            padding: 16px;
            border: 1px solid #E8EDF3;
            border-radius: 12px;
        }

        div[data-testid="stMetricValue"] {
            color: #172B4D;
        }

        .stButton > button[kind="primary"] {
            background-color: #168F88;
            border: none;
            border-radius: 8px;
            font-weight: 600;
        }

        .stButton > button[kind="primary"]:hover {
            background-color: #11756F;
        }

        hr {
            border-color: #E8EDF3;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


def page_header(eyebrow, title, description):
    st.markdown(
        f"""
        <div class="page-eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-description">{description}</div>
        """,
        unsafe_allow_html=True
    )


def kpi_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
