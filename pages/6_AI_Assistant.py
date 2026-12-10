
import streamlit as st
import pandas as pd
import numpy as np
import soundfile as sf
import io
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Teaching Assistant | Classroom Intelligence",
    page_icon="🤖",
    layout="wide"
)

# =====================================================
# PROFESSIONAL DARK THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at 8% 0%, rgba(60,105,190,.13), transparent 35%),
        radial-gradient(ellipse at 92% 8%, rgba(128,83,210,.10), transparent 30%),
        #0B1020;
    color: #F4F7FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

h1, h2, h3 {
    color: #F4F7FC !important;
    letter-spacing: -.02em;
}

p, label {
    color: #B7C4D9;
}

[data-testid="stSidebar"] {
    background: #0D1527;
    border-right: 1px solid rgba(148,163,184,.16);
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17243D, #111A2E);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 17px;
    padding: 20px;
}

[data-testid="stMetricLabel"] {
    color: #AAB8D0 !important;
}

[data-testid="stMetricValue"] {
    color: #F4F7FC !important;
}

.hero {
    background: linear-gradient(
        115deg,
        rgba(35,73,139,.72),
        rgba(67,49,125,.68)
    );
    border: 1px solid rgba(132,164,230,.22);
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero-tag {
    color: #A8C8FF;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #FFFFFF;
    font-size: 30px;
    font-weight: 750;
    margin-top: 10px;
}

.hero-description {
    color: #D5E1F6;
    font-size: 14px;
    margin-top: 8px;
}

.section-label {
    color: #8CB8FF;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.info-panel {
    background: rgba(91,155,255,.07);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 14px;
    padding: 17px;
    color: #C5D8F5;
    line-height: 1.7;
}

.suggestion-card {
    background: linear-gradient(145deg, #17243D, #111A2E);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
    color: #D5E1F6;
    line-height: 1.6;
}

div[data-testid="stFileUploader"] {
    background: #111A2E;
    border: 1px dashed rgba(91,155,255,.4);
    border-radius: 14px;
    padding: 12px;
}

div.stButton > button {
    background: linear-gradient(110deg, #347CEB, #6C61D9);
    color: white;
    border: 1px solid rgba(116,158,238,.34);
    border-radius: 10px;
    font-weight: 700;
}

hr {
    border-color: rgba(148,163,184,.16);
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">Classroom Intelligence / AI Workspace</div>
    <div class="hero-title">🤖 AI Teaching Assistant</div>
    <div class="hero-description">
        Review classroom indicators and generate data-based
        teaching suggestions using attendance and audio information.
    </div>
</div>
""", unsafe_allow_html=True)

# =====================================================
# LOAD ATTENDANCE DATA
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

st.markdown("### 📋 Classroom Data")

if not ATTENDANCE_FILE.exists():
    st.warning("No attendance data found. Run an attendance session first.")
    st.stop()

try:
    df = pd.read_csv(ATTENDANCE_FILE)

    required = [
        "Participant ID",
        "Duration",
        "Status",
        "Session Time"
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        st.error(
            "Attendance CSV is missing: " + ", ".join(missing)
        )
        st.stop()

    df.columns = df.columns.str.strip()

    df["Duration"] = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0)

    df["Status"] = (
        df["Status"].fillna("Unknown").astype(str).str.strip()
    )

    df["Participant ID"] = (
        df["Participant ID"].fillna("Unknown").astype(str)
    )

    df["Session Time"] = pd.to_datetime(
        df["Session Time"], errors="coerce"
    )

    valid_records = df.dropna(subset=["Session Time"])

    if valid_records.empty:
        st.error("No valid attendance session timestamps found.")
        st.stop()

    latest = (
        valid_records
        .sort_values("Session Time")
        .drop_duplicates("Participant ID", keep="last")
        .copy()
    )

except Exception as e:
    st.error(f"Could not read attendance data: {e}")
    st.stop()

# =====================================================
# CALCULATE CLASSROOM METRICS
# =====================================================

total = latest["Participant ID"].nunique()

present = int(
    (
        latest["Status"].str.lower() == "present"
    ).sum()
)

average_duration = (
    float(latest["Duration"].mean())
    if total else 0
)

attendance_rate = (
    present / total * 100
    if total else 0
)

# =====================================================
# METRIC CARDS
# =====================================================

st.markdown("### 📊 Classroom Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Participants", total)
col2.metric("Present Students", present)
col3.metric("Average Visible Duration", f"{average_duration:.2f} sec")
col4.metric("Attendance Rate", f"{attendance_rate:.1f}%")

st.divider()

# =====================================================
# AUDIO ANALYSIS
# =====================================================

st.markdown("### 🎤 Classroom Audio Analysis")

st.markdown("""
<div class="info-panel">
    Upload an optional classroom WAV recording to include
    its average audio energy in the classroom summary.
</div>
""", unsafe_allow_html=True)

audio_file = st.file_uploader(
    "Upload classroom WAV recording",
    type=["wav"],
    key="assistant_audio"
)

audio_level = None

if audio_file is not None:

    try:
        samples, sample_rate = sf.read(
            io.BytesIO(audio_file.getvalue())
        )

        if samples.ndim > 1:
            samples = samples.mean(axis=1)

        if len(samples) > 0 and sample_rate > 0:

            audio_level = float(
                np.sqrt(
                    np.mean(
                        samples.astype(np.float64) ** 2
                    )
                )
            )

            st.audio(audio_file)

            audio_col1, audio_col2 = st.columns(2)

            audio_col1.metric(
                "Average Audio Energy",
                f"{audio_level:.4f}"
            )

            audio_col2.metric(
                "Audio Duration",
                f"{len(samples) / sample_rate:.2f} sec"
            )

        else:
            st.warning("The uploaded audio contains no usable samples.")

    except Exception as e:
        st.error(f"Could not analyze audio: {e}")

st.divider()

# =====================================================
# TEACHING SUGGESTIONS
# =====================================================

st.markdown("### 💡 Teaching Suggestions")

st.caption(
    "Suggestions are generated using simple rules based on available data."
)

suggestions = []

if total == 0:

    suggestions.append(
        "No participants were recorded. Check the camera and start a new session."
    )

elif present == 0:

    suggestions.append(
        "No participants met the current 5-second presence threshold. "
        "Check camera visibility and session duration."
    )

elif present < total:

    suggestions.append(
        "Some participants did not meet the presence threshold. "
        "Review the attendance records."
    )

else:

    suggestions.append(
        "All recorded participants met the current presence threshold."
    )

if total > 0 and average_duration < 5:

    suggestions.append(
        "Average visible duration is low. Consider checking camera placement "
        "and running a longer session."
    )

if audio_file is None:

    suggestions.append(
        "Upload a classroom recording to include audio activity in this analysis."
    )

elif audio_level is not None:

    if audio_level < 0.01:
        suggestions.append(
            "Recorded audio energy is very low. Check microphone placement and volume."
        )
    else:
        suggestions.append(
            "Audio energy was detected. Review the recording to understand "
            "the classroom discussion."
        )

for i, suggestion in enumerate(suggestions, start=1):

    st.markdown(
        f"""
        <div class="suggestion-card">
            <b>💡 Suggestion {i}</b><br>
            {suggestion}
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()

# =====================================================
# PARTICIPANT DETAILS
# =====================================================

st.markdown("### 👥 Participant Details")

st.dataframe(
    latest[
        [
            "Participant ID",
            "Duration",
            "Status",
            "Session Time"
        ]
    ],
    width="stretch",
    hide_index=True
)

# =====================================================
# DATA INTERPRETATION
# =====================================================

st.divider()

st.markdown("### ℹ️ About This Assistant")

st.markdown("""
<div class="info-panel">
    <b>Current system capabilities</b><br>
    • Attendance-based classroom indicators.<br>
    • Average visible-duration calculation.<br>
    • Optional WAV audio-energy analysis.<br>
    • Rule-based teaching suggestions.<br><br>

    <b>Limitations:</b> This is a local rule-based assistant.
    It does not identify speech, measure student attention,
    determine understanding or make learning predictions.
</div>
""", unsafe_allow_html=True)

# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Classroom Intelligence · AI Teaching Assistant · Local Rule-Based Analysis"
)
