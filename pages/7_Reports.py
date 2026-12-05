
import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

st.set_page_config(
    page_title="Reports & Export",
    page_icon="📄",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

st.title("📄 Reports & Export")
st.write("Generate and download classroom attendance reports.")

st.divider()

# Check attendance file
if not ATTENDANCE_FILE.exists():
    st.warning("No attendance records found. Run an attendance session first.")
    st.stop()

# Read attendance data
try:
    df = pd.read_csv(ATTENDANCE_FILE)

    required_columns = [
        "Participant ID",
        "First Seen",
        "Duration",
        "Status",
        "Session Time"
    ]

    if not all(col in df.columns for col in required_columns):
        st.error("Attendance CSV is missing required columns.")
        st.stop()

    df["Duration"] = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0)

    df["Session Time"] = df["Session Time"].astype(str)

except Exception as e:
    st.error(f"Could not read attendance records: {e}")
    st.stop()

if df.empty:
    st.info("No attendance records available.")
    st.stop()

# Select session
st.subheader("📅 Select Classroom Session")

sessions = sorted(
    df["Session Time"].dropna().unique().tolist(),
    reverse=True
)

selected_session = st.selectbox(
    "Choose a session",
    sessions
)

session_df = df[
    df["Session Time"] == selected_session
].copy()

# Summary
total = len(session_df)
present = int(
    (session_df["Status"] == "Present").sum()
)
insufficient = int(
    (session_df["Status"] == "Insufficient Presence").sum()
)

average_duration = (
    session_df["Duration"].mean() if total else 0
)

st.divider()
st.subheader("📊 Attendance Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Participants", total)
col2.metric("Present", present)
col3.metric("Insufficient Presence", insufficient)
col4.metric("Average Duration", f"{average_duration:.2f} sec")

st.divider()

# Participant table
st.subheader("👨‍🎓 Participant Details")

report_df = session_df[
    [
        "Participant ID",
        "First Seen",
        "Duration",
        "Status"
    ]
].copy()

st.dataframe(
    report_df,
    use_container_width=True,
    hide_index=True
)

# CSV download
st.subheader("⬇️ Download CSV Report")

csv_data = report_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV",
    data=csv_data,
    file_name="classroom_attendance_report.csv",
    mime="text/csv"
)

# PDF generation
def create_pdf():

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "CLASSROOM ATTENDANCE REPORT",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            f"<b>Session Time:</b> {selected_session}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 5 * mm))

    story.append(
        Paragraph(
            f"<b>Total Participants:</b> {total}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Present:</b> {present}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Insufficient Presence:</b> {insufficient}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Average Visible Duration:</b> {average_duration:.2f} seconds",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            "PARTICIPANT DETAILS",
            styles["Heading2"]
        )
    )

    table_data = [
        ["Participant ID", "First Seen", "Duration (sec)", "Status"]
    ]

    for _, row in report_df.iterrows():
        table_data.append([
            str(row["Participant ID"]),
            str(row["First Seen"]),
            f"{row['Duration']:.2f}",
            str(row["Status"])
        ])

    table = Table(
        table_data,
        repeatRows=1,
        colWidths=[35 * mm, 35 * mm, 35 * mm, 65 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(table)

    story.append(Spacer(1, 10 * mm))

    story.append(
        Paragraph(
            "Note: Presence is determined using the configured "
            "minimum visible-duration threshold. These records "
            "are estimates from camera-based participant tracking.",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


st.divider()

st.subheader("📄 Download PDF Report")

if st.button("Generate PDF Report"):

    try:
        pdf_data = create_pdf()

        st.download_button(
            label="Download PDF",
            data=pdf_data,
            file_name="classroom_attendance_report.pdf",
            mime="application/pdf"
        )

        st.success("PDF report generated successfully!")

    except Exception as e:
        st.error(f"PDF generation failed: {e}")
