
import streamlit as st
import pandas as pd
from pathlib import Path

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Attendance Analytics | Classroom Intelligence",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: #0B1020;
    color: #F4F7FC;
}

.block-container {
    padding-top: 2rem;
    max-width: 1450px;
}

h1, h2, h3 {
    color: #F4F7FC !important;
}

p, label {
    color: #AAB8D0;
}

[data-testid="stSidebar"] {
    background: #0D1527;
    border-right: 1px solid rgba(148,163,184,.15);
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17243D, #111A2E);
    border: 1px solid rgba(91,155,255,.20);
    padding: 20px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #AAB8D0 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

div.stButton > button {
    background: linear-gradient(110deg, #347CEB, #765CE0);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button:hover {
    border: 1px solid #9BC0FF;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(148,163,184,.15);
    border-radius: 12px;
}

hr {
    border-color: rgba(148,163,184,.18);
}

</style>
""", unsafe_allow_html=True)

# ---------------- FIND ATTENDANCE CSV ----------------
BASE_DIR = Path(__file__).resolve().parent.parent

possible_paths = [
    BASE_DIR / "data" / "attendance.csv",
    BASE_DIR / "dashboard" / "data" / "attendance.csv"
]

CSV_FILE = next(
    (p for p in possible_paths if p.exists()),
    None
)

# ---------------- HEADER ----------------
st.markdown("## 📊 Attendance Analytics")
st.caption("CLASSROOM INTELLIGENCE  /  ATTENDANCE MONITORING")

st.markdown("""
### Monitor your classroom activity.
View participant records, attendance distribution
and average visible duration in one workspace.
""")

st.divider()

# ---------------- LOAD DATA ----------------
if CSV_FILE is None:
    st.error("Attendance CSV file not found.")
    st.info("Check whether data/attendance.csv exists in your project.")
    st.stop()

try:
    df = pd.read_csv(CSV_FILE)
    df.columns = df.columns.str.strip()

    if df.empty:
        st.warning("No attendance records available yet.")
        st.info("Start the live attendance system to generate records.")
        st.stop()

    # Validate required columns
    required_columns = [
        "Participant ID",
        "Status",
        "Duration"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(f"Missing CSV columns: {', '.join(missing_columns)}")
        st.stop()

    # Clean values
    df["Participant ID"] = df["Participant ID"].astype(str).str.strip()
    df["Status"] = df["Status"].fillna("Unknown").astype(str).str.strip()
    df["Duration"] = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0)

    # ---------------- CALCULATE METRICS ----------------
    total = df["Participant ID"].nunique()

    present = df[
        df["Status"].str.lower() == "present"
    ]["Participant ID"].nunique()

    other = total - present

    duration = df["Duration"].mean()

    attendance_rate = (
        (present / total) * 100 if total > 0 else 0
    )

    # ---------------- METRIC CARDS ----------------
    st.markdown("### Workspace Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Participants", total)
    c2.metric("Present", present)
    c3.metric("Other Status", other)
    c4.metric("Attendance Rate", f"{attendance_rate:.1f}%")

    st.divider()

    # ---------------- ANALYTICS SECTION ----------------
    left, right = st.columns([1.5, 1])

    with left:
        st.markdown("### 📈 Attendance Distribution")
        status_counts = df["Status"].value_counts()
        st.bar_chart(status_counts)

    with right:
        st.markdown("### ⏱️ Visibility Duration")
        st.metric(
            "Average Visible Duration",
            f"{duration:.2f} sec"
        )

        st.caption(
            "Average duration calculated from the available attendance records."
        )

        st.markdown("### 📌 Session Summary")
        st.write(f"Unique participants: **{total}**")
        st.write(f"Present participants: **{present}**")
        st.write(f"Other status participants: **{other}**")

    st.divider()

    # ---------------- ATTENDANCE RECORDS ----------------
    st.markdown("### 📋 Attendance Records")
    st.caption("Search and filter the available attendance data.")

    search_col, filter_col = st.columns([2, 1])

    with search_col:
        search = st.text_input(
            "Search Participant",
            placeholder="Enter participant ID..."
        )

    with filter_col:
        statuses = ["All"] + sorted(
            df["Status"].dropna().unique().tolist()
        )

        selected_status = st.selectbox(
            "Filter by Status",
            statuses
        )

    filtered_df = df.copy()

    if search:
        filtered_df = filtered_df[
            filtered_df["Participant ID"].str.contains(
                search, case=False, na=False
            )
        ]

    if selected_status != "All":
        filtered_df = filtered_df[
            filtered_df["Status"] == selected_status
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} records."
    )

    # ---------------- DOWNLOAD REPORT ----------------
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Attendance CSV",
        data=csv_data,
        file_name="attendance_report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.divider()

    # ---------------- REFRESH ----------------
    col1, col2 = st.columns([1, 4])

    with col1:
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.rerun()

    with col2:
        st.caption("Data source: Local attendance CSV")

    st.success("Attendance dashboard loaded successfully.")

except Exception as e:
    st.error(f"Unable to load attendance data: {e}")
