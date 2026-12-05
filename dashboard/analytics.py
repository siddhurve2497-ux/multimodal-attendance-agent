
import streamlit as st
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Multimodal Attendance System",
    page_icon="📊",
    layout="wide"
)

# Find attendance CSV
BASE_DIR = Path(__file__).resolve().parent.parent

possible_paths = [
    BASE_DIR / "data" / "attendance.csv",
    BASE_DIR / "dashboard" / "data" / "attendance.csv"
]

CSV_FILE = next(
    (p for p in possible_paths if p.exists()),
    None
)

# Dashboard title
st.title("📊 Multimodal Attendance Dashboard")
st.caption("Face Recognition Based Attendance Management")

st.divider()

# Load attendance data
if CSV_FILE is None:
    st.error("Attendance CSV file not found!")
    st.stop()

try:
    df = pd.read_csv(CSV_FILE)

    if df.empty:
        st.warning("No attendance records available yet.")
        st.stop()

    # Clean column names
    df.columns = df.columns.str.strip()

    # Calculate statistics
    total = df["Participant ID"].nunique()
    present = df[
        df["Status"].str.strip().str.lower() == "present"
    ]["Participant ID"].nunique()

    other = total - present

    duration = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0).mean()

    # Dashboard metrics
    st.subheader("Attendance Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Participants", total)
    col2.metric("Present", present)
    col3.metric("Other Status", other)

    st.divider()

    # Attendance table
    st.subheader("📋 Attendance Records")

    st.dataframe(df, width="stretch")

    # Duration
    st.subheader("⏱️ Average Visible Duration")

    st.metric(
        "Average Duration",
        f"{duration:.2f} seconds"
    )

    # Attendance chart
    st.subheader("📈 Attendance Status")

    status_counts = df["Status"].value_counts()

    st.bar_chart(status_counts)

    # Refresh
    if st.button("🔄 Refresh Attendance"):
        st.rerun()

    st.success("Dashboard loaded successfully!")

except Exception as e:
    st.error(f"Error loading attendance: {e}")
