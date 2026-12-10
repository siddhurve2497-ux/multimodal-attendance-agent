
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import wave
import io
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Engagement Analytics | Classroom Intelligence",
    page_icon="📊",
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
    background: linear-gradient(115deg, rgba(35,73,139,.72),
                rgba(67,49,125,.68));
    border: 1px solid rgba(132,164,230,.22);
    border-radius: 20px;
    padding: 28px 30px;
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
    margin-bottom: 8px;
}

.info-panel {
    background: rgba(91,155,255,.07);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 14px;
    padding: 17px;
    color: #C5D8F5;
    line-height: 1.7;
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
# PAGE HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">Classroom Intelligence / Analytics</div>
    <div class="hero-title">📊 Engagement Analytics</div>
    <div class="hero-description">
        Monitor classroom attendance indicators, participant visibility
        and audio activity in one analytics workspace.
    </div>
</div>
""", unsafe_allow_html=True)

# =====================================================
# LOAD ATTENDANCE DATA
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

st.markdown('<div class="section-label">Attendance Monitoring</div>',
            unsafe_allow_html=True)

if not ATTENDANCE_FILE.exists():
    st.warning("Attendance file not found. Please run a live attendance session first.")
    st.stop()

try:
    df = pd.read_csv(ATTENDANCE_FILE)

except Exception as e:
    st.error(f"Unable to read attendance file: {e}")
    st.stop()

if df.empty:
    st.info("No attendance records available yet.")
    st.stop()

# =====================================================
# VALIDATE DATA
# =====================================================

required_columns = [
    "Participant ID",
    "Duration",
    "Status",
    "Session Time"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "Attendance CSV is missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

df.columns = df.columns.str.strip()

df["Participant ID"] = df["Participant ID"].fillna("Unknown").astype(str)
df["Duration"] = pd.to_numeric(
    df["Duration"], errors="coerce"
).fillna(0)

df["Status"] = (
    df["Status"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)

df["Session Time"] = pd.to_datetime(
    df["Session Time"], errors="coerce"
)

# Latest record for each participant
valid_records = df.dropna(subset=["Session Time"])

if valid_records.empty:
    st.error("No valid session timestamps were found in the attendance CSV.")
    st.stop()

latest = (
    valid_records
    .sort_values("Session Time")
    .drop_duplicates(
        subset="Participant ID",
        keep="last"
    )
    .copy()
)

# =====================================================
# CALCULATE METRICS
# =====================================================

total = latest["Participant ID"].nunique()

present = latest[
    latest["Status"].str.lower() == "present"
]["Participant ID"].nunique()

other = max(0, total - present)

average_duration = (
    latest["Duration"].mean()
    if total else 0
)

attendance_rate = (
    (present / total) * 100
    if total else 0
)

# =====================================================
# METRIC CARDS
# =====================================================

st.markdown("### Workspace Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Participants",
    total
)

col2.metric(
    "Present Students",
    int(present)
)

col3.metric(
    "Other Status",
    int(other)
)

col4.metric(
    "Attendance Rate",
    f"{attendance_rate:.1f}%"
)

st.write("")

col5, col6 = st.columns(2)

col5.metric(
    "Average Visible Duration",
    f"{average_duration:.2f} sec"
)

col6.metric(
    "Attendance Records",
    len(df)
)

st.divider()

# =====================================================
# ATTENDANCE DISTRIBUTION
# =====================================================

st.markdown("### 📋 Attendance Distribution")

chart1, chart2 = st.columns(2)

status_count = (
    latest["Status"]
    .value_counts()
    .reset_index()
)

status_count.columns = ["Status", "Students"]

with chart1:
    st.markdown("#### Attendance Status")

    fig1 = px.pie(
        status_count,
        names="Status",
        values="Students",
        hole=0.55,
        title="Participant Distribution",
        color_discrete_sequence=[
            "#5B9BFF",
            "#9B7BFF",
            "#42D6C5",
            "#F4B860"
        ]
    )

    fig1.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111A2E",
        plot_bgcolor="#111A2E",
        font=dict(color="#D5E1F6"),
        legend_title_text="Status",
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(
        fig1,
        width="stretch"
    )

with chart2:
    st.markdown("#### Visibility Duration")

    fig2 = px.bar(
        latest,
        x="Participant ID",
        y="Duration",
        color="Status",
        title="Estimated Visible Duration by Participant",
        labels={
            "Duration": "Duration (seconds)",
            "Participant ID": "Participant"
        },
        color_discrete_sequence=[
            "#5B9BFF",
            "#9B7BFF",
            "#42D6C5",
            "#F4B860"
        ]
    )

    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111A2E",
        plot_bgcolor="#111A2E",
        font=dict(color="#D5E1F6"),
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(
        fig2,
        width="stretch"
    )

# =====================================================
# PARTICIPANT RECORDS
# =====================================================

st.divider()

st.markdown("### 👥 Participant Analytics")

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
# AUDIO ACTIVITY ANALYSIS
# =====================================================

st.divider()

st.markdown("### 🎤 Classroom Audio Activity")

st.markdown("""
<div class="info-panel">
    Upload a classroom WAV recording to calculate sound energy
    and visualize audio activity over time.
</div>
""", unsafe_allow_html=True)

audio_file = st.file_uploader(
    "Upload classroom audio recording",
    type=["wav"],
    key="engagement_audio"
)

if audio_file is not None:

    st.success("Audio uploaded successfully!")

    st.audio(audio_file)

    try:
        with wave.open(
            io.BytesIO(audio_file.getvalue()), "rb"
        ) as audio:

            channels = audio.getnchannels()
            sample_rate = audio.getframerate()
            sample_width = audio.getsampwidth()
            frame_count = audio.getnframes()

            frames = audio.readframes(frame_count)

        # Convert WAV data into numeric samples
        if sample_width == 1:
            samples = np.frombuffer(
                frames, dtype=np.uint8
            ).astype(np.float32) - 128

        elif sample_width == 2:
            samples = np.frombuffer(
                frames, dtype=np.int16
            ).astype(np.float32)

        elif sample_width == 4:
            samples = np.frombuffer(
                frames, dtype=np.int32
            ).astype(np.float32)

        else:
            st.error("Unsupported WAV sample format.")
            st.stop()

        if sample_rate <= 0 or len(samples) == 0:
            st.error("The uploaded audio has no usable samples.")
            st.stop()

        # Convert stereo to mono
        if channels > 1:
            samples = samples.reshape(
                -1, channels
            ).mean(axis=1)

        duration = len(samples) / sample_rate

        # Calculate sound energy per second
        chunk_size = sample_rate
        levels = []

        for i in range(0, len(samples), chunk_size):

            chunk = samples[i:i + chunk_size]

            if len(chunk) > 0:
                level = float(
                    np.sqrt(np.mean(chunk ** 2))
                )
                levels.append(level)

        if not levels:
            st.warning("No audio activity could be calculated.")
            st.stop()

        average_level = float(np.mean(levels))

        # Audio metrics
        audio_col1, audio_col2, audio_col3 = st.columns(3)

        audio_col1.metric(
            "Audio Duration",
            f"{duration:.2f} sec"
        )

        audio_col2.metric(
            "Average Sound Level",
            f"{average_level:.2f}"
        )

        audio_col3.metric(
            "Sample Rate",
            f"{sample_rate:,} Hz"
        )

        # Audio activity chart
        st.markdown("#### 🔊 Sound Activity Over Time")

        fig3 = go.Figure()

        fig3.add_trace(
            go.Bar(
                x=list(range(len(levels))),
                y=levels,
                marker_color="#9B7BFF",
                name="Sound Level"
            )
        )

        fig3.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111A2E",
            plot_bgcolor="#111A2E",
            font=dict(color="#D5E1F6"),
            title="Classroom Sound Activity",
            xaxis_title="Time (seconds)",
            yaxis_title="Sound Level",
            margin=dict(l=15, r=15, t=55, b=15)
        )

        st.plotly_chart(
            fig3,
            width="stretch"
        )

        st.success("Audio activity analysis completed.")

    except Exception as e:
        st.error(f"Audio analysis failed: {e}")

else:
    st.info("Upload a WAV file to view classroom sound activity.")

# =====================================================
# INTERPRETATION AND FOOTER
# =====================================================

st.divider()

st.markdown("### ℹ️ Data Interpretation")

st.markdown("""
<div class="info-panel">
    <b>Important:</b><br>
    • Visibility duration estimates how long a participant was detected.<br>
    • Attendance status is based on the existing attendance records.<br>
    • Audio energy indicates sound amplitude, not speech content.<br>
    • These indicators do not directly measure attention, understanding
    or learning outcomes.
</div>
""", unsafe_allow_html=True)

st.caption(
    "Classroom Intelligence · Engagement Analytics · Local Data Processing"
)
