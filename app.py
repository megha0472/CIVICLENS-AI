import os
from pathlib import Path

import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from database import init_db, get_cases, get_case, update_status
from agent import run_agent

# Load local environment variables
load_dotenv(Path(__file__).with_name(".env"))

# Read API key locally or from Streamlit Cloud Secrets
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    try:
        api_key = st.secrets.get("GOOGLE_API_KEY")
    except Exception:
        api_key = None


st.set_page_config(
    page_title="CIVICLENS AI | Smart Civic Governance",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# ---------------- DESIGN SYSTEM ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f4f7fb;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #101f35;
}

[data-testid="stSidebar"] * {
    color: #e8f1fb;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #c5d3e4;
}

.hero {
    background: linear-gradient(115deg, #10243e 0%, #174b67 60%, #087e8b 100%);
    padding: 34px 38px;
    border-radius: 20px;
    color: white;
    margin-bottom: 26px;
    box-shadow: 0 12px 30px rgba(16, 36, 62, .13);
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
    margin: 0;
    letter-spacing: -1px;
}

.hero p {
    color: #d8eaf2;
    font-size: 15px;
    margin: 9px 0 0;
}

.eyebrow {
    color: #77e3d1;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 9px;
}

.metric-card {
    background: white;
    border: 1px solid #e5eaf1;
    padding: 21px;
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(20, 40, 70, .035);
    min-height: 120px;
}

.metric-label {
    color: #718096;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #152c46;
    font-size: 31px;
    font-weight: 800;
    margin-top: 8px;
}

.section-heading {
    font-size: 21px;
    font-weight: 800;
    color: #172d46;
    margin: 12px 0 5px;
}

.section-subtitle {
    color: #7b899b;
    font-size: 13px;
    margin-bottom: 18px;
}

.info-card {
    background: white;
    border: 1px solid #e5eaf1;
    padding: 22px;
    border-radius: 16px;
    margin-bottom: 16px;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #087e8b, #126b88);
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 45px;
}

.stButton > button {
    border-radius: 9px;
}

.stTextInput input, .stTextArea textarea {
    border-radius: 10px;
}

div[data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #e1e8ef;
}

button[data-baseweb="tab"] {
    font-weight: 700;
    padding: 12px 18px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #e5eaf1;
    border-radius: 12px;
    overflow: hidden;
}

.footer {
    text-align: center;
    color: #8492a6;
    font-size: 12px;
    padding: 30px 0 5px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## 🏙️ CIVICLENS")
    st.caption("SMART CIVIC GOVERNANCE PLATFORM")
    st.divider()

    st.markdown("### Platform")
    st.markdown("🟢 AI Triage Engine")
    st.markdown("🔵 Case Management")
    st.markdown("🟣 Duplicate Detection")
    st.markdown("🟠 Department Routing")

    st.divider()

    st.markdown("### System Status")
    st.success("Application Online")
    st.caption("AI-powered civic infrastructure management")
    st.divider()

    st.caption("CIVICLENS AI • Prototype Edition")


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <div class="eyebrow">INTELLIGENT PUBLIC SERVICE MANAGEMENT</div>
    <h1>🏙️ CIVICLENS AI</h1>
    <p>Transforming citizen complaints into actionable civic intelligence.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- NAVIGATION ----------------

report_tab, dashboard_tab, about_tab = st.tabs([
    "✚  Report an Issue",
    "▦  Command Dashboard",
    "◈  About Platform"
])


# =====================================================
# REPORT AN ISSUE
# =====================================================

with report_tab:

    st.markdown(
        '<div class="section-heading">Submit a Civic Report</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Report infrastructure problems and let our AI agent analyse, classify and route them.</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("#### 📝 Complaint Information")

        with st.form("report_form", clear_on_submit=True):

            description = st.text_area(
                "Describe the issue *",
                placeholder="Example: A deep pothole near a school gate is creating an accident risk for two-wheelers...",
                height=145
            )

            location = st.text_input(
                "Location / Landmark *",
                placeholder="Street, landmark, area, city"
            )

            photo = st.file_uploader(
                "Supporting photograph (optional)",
                type=["png", "jpg", "jpeg", "webp"]
            )

            st.caption(
                "Provide accurate information to help authorities assess the complaint."
            )

            submitted = st.form_submit_button(
                "✦  Analyse Report & Create Case",
                type="primary",
                use_container_width=True
            )

    if submitted:

        if not description.strip() or not location.strip():
            st.error(
                "Please provide both the complaint description and location."
            )

        else:

            if not api_key:
                st.error(
                    "Gemini API key not found. Please configure GOOGLE_API_KEY "
                    "in your local .env file or Streamlit Cloud Secrets."
                )
            else:
                try:
                    with st.spinner(
                        "CIVICLENS AI is analysing your complaint..."
                    ):

                        image_bytes = photo.getvalue() if photo else None

                        result = run_agent(
                            description.strip(),
                            location.strip(),
                            image_bytes,
                            photo.type if photo else None,
                            api_key,
                            photo.name if photo else None
                        )

                    st.success(
                        f"Case successfully created: {result['case_id']}"
                    )

                    st.caption(result["analysis_note"])

                    if result["duplicate_of"]:
                        st.warning(
                            f"Possible duplicate detected. Linked case: "
                            f"{result['duplicate_of']}. "
                            "Please verify before merging."
                        )

                        with st.expander("View similar cases"):
                            st.dataframe(
                                pd.DataFrame(result["duplicate_candidates"]),
                                use_container_width=True,
                                hide_index=True
                            )

                    st.markdown("### AI Assessment")

                    c1, c2, c3 = st.columns(3)

                    c1.metric("Issue Category", result["category"])
                    c2.metric("Urgency", result["urgency"])
                    c3.metric(
                        "Urgency Score",
                        f"{result['urgency_score']}/100"
                    )

                    with st.container(border=True):

                        st.markdown("#### AI-Generated Summary")
                        st.write(result["summary"])

                        st.markdown("#### Responsible Department")
                        st.info(result["department"])

                        st.markdown("#### Recommended Action Plan")
                        st.markdown(result["action_plan"])

                        if photo:
                            st.image(
                                photo,
                                caption="Citizen-provided supporting photograph",
                                width=350
                            )

                    st.warning(
                        "AI recommendations require verification by an "
                        "authorised human officer."
                    )

                except Exception as e:
                    st.error(
                        f"Unable to process the complaint: {e}"
                    )


# =====================================================
# COMMAND DASHBOARD
# =====================================================

with dashboard_tab:

    cases = get_cases()

    st.markdown(
        '<div class="section-heading">Civic Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Monitor complaints, operational progress and resolution performance.</div>',
        unsafe_allow_html=True
    )

    total = len(cases)
    opened = sum(c["status"] == "Open" for c in cases)
    progress = sum(c["status"] == "In Progress" for c in cases)
    resolved = sum(c["status"] == "Resolved" for c in cases)

    metrics = [
        ("TOTAL CASES", total),
        ("OPEN CASES", opened),
        ("IN PROGRESS", progress),
        ("RESOLVED", resolved)
    ]

    cols = st.columns(4)

    for col, (label, value) in zip(cols, metrics):

        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    if cases:

        left, right = st.columns([1, 1])

        with left:

            st.markdown("#### Case Status Distribution")

            status_df = pd.DataFrame({
                "Status": ["Open", "In Progress", "Resolved"],
                "Cases": [opened, progress, resolved]
            })

            st.bar_chart(
                status_df.set_index("Status"),
                color="#087e8b"
            )

        with right:

            st.markdown("#### Issue Categories")

            category_df = pd.DataFrame(cases)

            category_counts = (
                category_df["category"]
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Cases")
            )

            st.bar_chart(
                category_counts.set_index("Category"),
                color="#2776a6"
            )

        st.divider()

        st.markdown("#### All Registered Cases")

        df = pd.DataFrame(cases)

        display_df = df[
            [
                "case_id",
                "category",
                "urgency",
                "urgency_score",
                "department",
                "status",
                "location",
                "created_at"
            ]
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("#### Case Management")

        ids = [c["case_id"] for c in cases]

        selected = st.selectbox(
            "Select a case to manage",
            ids,
            format_func=lambda x: (
                f"{x} — "
                f"{next(c['category'] for c in cases if c['case_id'] == x)}"
            )
        )

        current = get_case(selected)

        with st.container(border=True):

            st.markdown(f"### {current['case_id']}")

            st.write(f"**Issue:** {current['category']}")
            st.write(f"**Location:** {current['location']}")
            st.write(
                f"**Urgency:** {current['urgency']} "
                f"({current['urgency_score']}/100)"
            )
            st.write(f"**Department:** {current['department']}")

            st.write("**Description:**")
            st.write(current["description"])

            st.write("**AI Summary:**")
            st.write(current["summary"])

            st.write("**Recommended Action Plan:**")
            st.markdown(current["action_plan"])

            st.write(
                f"**Possible Duplicate:** "
                f"{current['duplicate_of'] or 'None detected'}"
            )

            st.write(f"**Created:** {current['created_at']}")
            st.write(f"**Last Updated:** {current['updated_at']}")

            st.divider()

            new_status = st.selectbox(
                "Update case status",
                ["Open", "In Progress", "Resolved"],
                index=["Open", "In Progress", "Resolved"].index(
                    current["status"]
                )
            )

            if st.button("Save Status Update", type="primary"):

                update_status(selected, new_status)

                st.success(
                    f"{selected} updated successfully."
                )

                st.rerun()

    else:

        st.info(
            "No complaints registered yet. Submit your first civic report "
            "to activate the dashboard."
        )


# =====================================================
# ABOUT PLATFORM
# =====================================================

with about_tab:

    st.markdown(
        '<div class="section-heading">About CIVICLENS AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">An AI-powered civic infrastructure reporting and accountability platform.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="info-card">
        <h3>🌐 Our Vision</h3>
        CIVICLENS AI aims to improve civic service delivery by transforming
        unstructured citizen complaints into organised, prioritised and
        trackable cases.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ Intelligent Agent Workflow")

    workflow = [
        (
            "01",
            "Citizen Input",
            "Accept complaint descriptions and supporting photographs."
        ),
        (
            "02",
            "AI Assessment",
            "Understand the issue, classify it and estimate urgency."
        ),
        (
            "03",
            "Duplicate Detection",
            "Identify potentially similar reports already in the system."
        ),
        (
            "04",
            "Department Routing",
            "Recommend the appropriate department."
        ),
        (
            "05",
            "Action Planning",
            "Generate a suggested response and action plan."
        ),
        (
            "06",
            "Case Accountability",
            "Create and track cases through their lifecycle."
        )
    ]

    for number, heading, detail in workflow:

        st.markdown(
            f"""
            <div class="info-card">
                <span style="color:#087e8b;font-weight:800;">{number}</span>
                <strong style="color:#172d46;font-size:16px;">
                    &nbsp; {heading}
                </strong>
                <p style="color:#718096;margin:7px 0 0 35px;">
                    {detail}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.warning(
        "CIVICLENS AI is a prototype. AI-generated classifications, "
        "urgency scores and action plans are recommendations, not official "
        "government decisions. Human verification is essential."
    )


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    CIVICLENS AI · Intelligent Civic Infrastructure Management<br>
    Built for smarter, more accountable public services.
</div>
""", unsafe_allow_html=True)