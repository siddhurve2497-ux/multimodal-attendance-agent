
import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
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

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

# --------------------------------------------------
# THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #0B1020;
    color: #F4F7FC;
}

section[data-testid="stSidebar"] {
    background: #111A2E;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #172B50, #25204D);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #34466D;
    margin-bottom: 25px;
}

.hero h1 {
    color: #FFFFFF;
    font-size: 32px;
    margin-bottom: 8px;
}

.hero p {
    color: #B8C7E3;
    font-size: 15px;
    margin-bottom: 0;
}

.section-title {
    color: #F4F7FC;
    font-size: 21px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 15px;
}

.metric-card {
    background: #111A2E;
    border: 1px solid #263957;
    border-radius: 14px;
    padding: 18px;
    min-height: 110px;
}

.metric-label {
    color: #9AA9C2;
    font-size: 13px;
    margin-bottom: 10px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 700;
}

.info-card {
    background: #111A2E;
    border: 1px solid #263957;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 15px;
}

.info-card h3 {
    color: #FFFFFF;
    font-size: 18px;
}

.info-card p {
    color: #AAB8D0;
    font-size: 14px;
}

.stDownloadButton button,
.stButton button {
    border-radius: 9px;
    font-weight: 600;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #263957;
    border-radius: 12px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>📄 Reports & Export</h1>
    <p>
        Generate classroom attendance reports,
        review participant records and export session data.
    </p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD ATTENDANCE DATA
# --------------------------------------------------

if not ATTENDANCE_FILE.exists():
    st.warning(
        "No attendance records found. "
        "Run a Live Attendance session first."
    )
    st.stop()

try:
    df = pd.read_csv(ATTENDANCE_FILE)

    # Clean column names before validation
    df.columns = df.columns.str.strip()

    required_columns = [
        "Participant ID",
        "First Seen",
        "Duration",
        "Status",
        "Session Time"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            "Attendance CSV is missing these columns: "
            + ", ".join(missing_columns)
        )
        st.stop()

    df["Duration"] = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0)

    df["Session Time"] = df["Session Time"].fillna("").astype(str)

    df["Status"] = df["Status"].fillna("Unknown").astype(str)

    df["Participant ID"] = (
        df["Participant ID"].fillna("Unknown").astype(str)
    )

    df["First Seen"] = df["First Seen"].fillna("").astype(str)

except Exception as e:
    st.error(f"Could not read attendance records: {e}")
    st.stop()

if df.empty:
    st.info("No attendance records available yet.")
    st.stop()

# --------------------------------------------------
# SESSION SELECTION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📅 Select Classroom Session</div>',
    unsafe_allow_html=True
)

sessions = sorted(
    [
        session for session in df["Session Time"].unique()
        if session.strip()
    ],
    reverse=True
)

if not sessions:
    st.warning("No valid classroom sessions were found.")
    st.stop()

selected_session = st.selectbox(
    "Choose a session",
    sessions
)

session_df = df[
    df["Session Time"] == selected_session
].copy()

if session_df.empty:
    st.info("No participant records found for this session.")
    st.stop()

# --------------------------------------------------
# ATTENDANCE SUMMARY
# --------------------------------------------------

total = len(session_df)

present = int(
    (session_df["Status"].str.strip().str.lower() == "present").sum()
)

insufficient = int(
    (
        session_df["Status"].str.strip().str.lower()
        == "insufficient presence"
    ).sum()
)

average_duration = session_df["Duration"].mean()

st.markdown(
    '<div class="section-title">📊 Attendance Summary</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "Total Participants", total),
    (col2, "Present", present),
    (col3, "Insufficient Presence", insufficient),
    (col4, "Average Duration", f"{average_duration:.2f} sec")
]

for column, label, value in metrics:
    with column:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

# --------------------------------------------------
# PARTICIPANT DETAILS
# --------------------------------------------------

st.markdown(
    '<div class="section-title">👨‍🎓 Participant Details</div>',
    unsafe_allow_html=True
)

report_df = session_df[
    [
        "Participant ID",
        "First Seen",
        "Duration",
        "Status"
    ]
].copy()

report_df["Duration"] = report_df["Duration"].round(2)

st.dataframe(
    report_df,
    width="stretch",
    hide_index=True
)

# --------------------------------------------------
# CSV DOWNLOAD
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📥 Export CSV Report</div>',
    unsafe_allow_html=True
)

csv_data = report_df.to_csv(index=False).encode("utf-8-sig")

st.markdown("""
<div class="info-card">
    <h3>📊 CSV Attendance Report</h3>
    <p>
        Download the selected session's participant records
        in spreadsheet-compatible CSV format.
    </p>
</div>
""", unsafe_allow_html=True)

st.download_button(
    label="⬇️ Download CSV Report",
    data=csv_data,
    file_name="classroom_attendance_report.csv",
    mime="text/csv",
    key="download_csv_report"
)

# --------------------------------------------------
# PDF GENERATION
# --------------------------------------------------

def create_pdf():

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#263B5E"),
        fontSize=18,
        leading=23,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=9,
        leading=14
    )

    note_style = ParagraphStyle(
        "ReportNote",
        parent=styles["Italic"],
        fontSize=8,
        leading=12,
        textColor=colors.HexColor("#555555")
    )

    story = []

    story.append(
        Paragraph(
            "CLASSROOM ATTENDANCE REPORT",
            title_style
        )
    )

    story.append(Spacer(1, 5 * mm))

    safe_session = escape(selected_session)

    story.append(
        Paragraph(
            f"<b>Session Time:</b> {safe_session}",
            normal_style
        )
    )

    story.append(Spacer(1, 4 * mm))

    summary_items = [
        ["Attendance Summary", "Value"],
        ["Total Participants", str(total)],
        ["Present", str(present)],
        ["Insufficient Presence", str(insufficient)],
        [
            "Average Visible Duration",
            f"{average_duration:.2f} seconds"
        ]
    ]

    summary_table = Table(
        summary_items,
        colWidths=[85 * mm, 85 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(summary_table)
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
            Paragraph(escape(str(row["Participant ID"])), normal_style),
            Paragraph(escape(str(row["First Seen"])), normal_style),
            f"{float(row['Duration']):.2f}",
            Paragraph(escape(str(row["Status"])), normal_style)
        ])

    participant_table = Table(
        table_data,
        repeatRows=1,
        colWidths=[35 * mm, 45 * mm, 35 * mm, 55 * mm]
    )

    participant_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(participant_table)
    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            "Note: Presence is determined using the configured "
            "minimum visible-duration threshold. These records "
            "are estimates from camera-based participant tracking.",
            note_style
        )
    )

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()

# --------------------------------------------------
# PDF DOWNLOAD
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📄 Export PDF Report</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="info-card">
    <h3>📑 Professional PDF Report</h3>
    <p>
        Generate a printable report containing session information,
        attendance summary and participant details.
    </p>
</div>
""", unsafe_allow_html=True)

if st.button(
    "⚙️ Generate PDF Report",
    type="primary",
    use_container_width=True
):
    try:
        pdf_data = create_pdf()

        st.success("PDF report generated successfully!")

        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_data,
            file_name="classroom_attendance_report.pdf",
            mime="application/pdf",
            key="download_pdf_report"
        )

    except Exception as e:
        st.error(f"PDF generation failed: {e}")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Classroom Intelligence | Multimodal Attendance Agent "
    "• Reports & Export"
)
