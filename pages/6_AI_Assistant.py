
import streamlit as st
import pandas as pd
import numpy as np
import soundfile as sf
import io
from pathlib import Path

st.set_page_config(
    page_title="AI Teaching Assistant",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"

st.title("🤖 AI Teaching Assistant")
st.write("Classroom activity insights and teaching suggestions.")

st.divider()

st.subheader("📋 Classroom Data")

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

    if not all(col in df.columns for col in required):
        st.error("Attendance CSV is missing required columns.")
        st.stop()

    df["Duration"] = pd.to_numeric(
        df["Duration"], errors="coerce"
    ).fillna(0)

    latest = (
        df.sort_values("Session Time")
        .drop_duplicates("Participant ID", keep="last")
    )

except Exception as e:
    st.error(f"Could not read attendance data: {e}")
    st.stop()

total = len(latest)
present = int((latest["Status"] == "Present").sum())
average_duration = (
    float(latest["Duration"].mean()) if total else 0
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Participants", total)
col2.metric("Present Students", present)
col3.metric("Average Visible Duration", f"{average_duration:.2f} sec")

st.divider()

# Optional audio analysis
st.subheader("🎤 Classroom Audio")

audio_file = st.file_uploader(
    "Upload classroom WAV recording (optional)",
    type=["wav"]
)

audio_level = None

if audio_file is not None:
    try:
        samples, sample_rate = sf.read(
            io.BytesIO(audio_file.getvalue())
        )

        if samples.ndim > 1:
            samples = samples.mean(axis=1)

        if len(samples) > 0:
            audio_level = float(
                np.sqrt(np.mean(samples.astype(np.float64) ** 2))
            )

            st.audio(audio_file)
            st.metric("Average Audio Energy", f"{audio_level:.4f}")

    except Exception as e:
        st.error(f"Could not analyze audio: {e}")

st.divider()

# Generate suggestions
st.subheader("💡 Teaching Suggestions")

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

if audio_level is None:
    suggestions.append(
        "Upload a classroom recording to include audio activity in this analysis."
    )
elif audio_level < 0.01:
    suggestions.append(
        "Recorded audio energy is very low. Check microphone placement and volume."
    )
else:
    suggestions.append(
        "Audio energy was detected. Review the recording to understand "
        "the classroom discussion."
    )

for i, suggestion in enumerate(suggestions, start=1):
    st.info(f"**Suggestion {i}:** {suggestion}")

st.divider()

st.subheader("📊 Participant Details")

st.dataframe(
    latest[
        ["Participant ID", "Duration", "Status", "Session Time"]
    ],
    use_container_width=True,
    hide_index=True
)

st.caption(
    "This is a local rule-based assistant. Its suggestions use attendance "
    "and audio energy indicators. It does not identify speech, measure "
    "attention, or determine student understanding."
)
