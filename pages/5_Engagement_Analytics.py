
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Engagement Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Classroom Engagement Analytics")
st.write("View attendance and classroom activity indicators.")

st.divider()

# Find attendance CSV
BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

if not ATTENDANCE_FILE.exists():
    st.warning("Attendance file not found. Please run a session first.")
    st.stop()

# Read attendance data
df = pd.read_csv(ATTENDANCE_FILE)

required_columns = [
    "Participant ID",
    "Duration",
    "Status",
    "Session Time"
]

if not all(column in df.columns for column in required_columns):
    st.error("Attendance CSV is missing required columns.")
    st.stop()

df["Duration"] = pd.to_numeric(
    df["Duration"], errors="coerce"
).fillna(0)

df["Status"] = df["Status"].fillna("Unknown")

# Latest record for each participant
latest = (
    df.sort_values("Session Time")
    .drop_duplicates(subset="Participant ID", keep="last")
)

total = len(latest)
present = (latest["Status"] == "Present").sum()
average_duration = latest["Duration"].mean() if total else 0

# Metrics
col1, col2, col3 = st.columns(3)

col1.metric("Total Participants", total)
col2.metric("Present Students", int(present))
col3.metric("Average Visible Duration", f"{average_duration:.2f} sec")

st.divider()

# Attendance chart
st.subheader("📋 Attendance Status")

status_count = latest["Status"].value_counts().reset_index()
status_count.columns = ["Status", "Students"]

fig1 = px.pie(
    status_count,
    names="Status",
    values="Students",
    title="Attendance Distribution",
    hole=0.4
)

st.plotly_chart(fig1, use_container_width=True)

# Participant duration chart
st.subheader("⏱️ Participant Visibility Duration")

fig2 = px.bar(
    latest,
    x="Participant ID",
    y="Duration",
    color="Status",
    title="Estimated Visible Duration by Participant",
    labels={
        "Duration": "Duration (seconds)",
        "Participant ID": "Participant"
    }
)

st.plotly_chart(fig2, use_container_width=True)

# Session activity
st.subheader("🎤 Classroom Audio Activity")

st.write(
    "Upload a WAV recording to view its average sound activity."
)

audio_file = st.file_uploader(
    "Upload classroom audio",
    type=["wav"]
)

if audio_file is not None:
    import numpy as np
    import wave
    import io

    try:
        with wave.open(io.BytesIO(audio_file.getvalue()), "rb") as audio:
            channels = audio.getnchannels()
            sample_rate = audio.getframerate()
            sample_width = audio.getsampwidth()
            frames = audio.readframes(audio.getnframes())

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
            st.error("Unsupported WAV audio format.")
            st.stop()

        if channels > 1:
            samples = samples.reshape(-1, channels).mean(axis=1)

        chunk_size = sample_rate
        levels = []

        for i in range(0, len(samples), chunk_size):
            chunk = samples[i:i + chunk_size]

            if len(chunk) > 0:
                levels.append(float(np.sqrt(np.mean(chunk ** 2))))

        if levels:
            st.metric(
                "Average Classroom Sound Level",
                f"{np.mean(levels):.2f}"
            )

            fig3 = px.bar(
                x=list(range(len(levels))),
                y=levels,
                labels={
                    "x": "Time (seconds)",
                    "y": "Sound Level"
                },
                title="Classroom Sound Activity"
            )

            st.plotly_chart(fig3, use_container_width=True)

    except Exception as e:
        st.error(f"Audio analysis failed: {e}")

else:
    st.info("Upload a WAV file to view classroom sound activity.")

st.divider()

st.caption(
    "Note: Visibility duration and audio energy are activity indicators. "
    "They do not directly measure student attention, understanding, or learning."
)
