
import streamlit as st
import sys
from pathlib import Path
from streamlit_webrtc import webrtc_streamer, WebRtcMode

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from attendance.webcam_processor import WebcamProcessor
from attendance.attendance import save_attendance

st.set_page_config(
    page_title="Live Attendance",
    page_icon="🎥",
    layout="wide"
)

st.title("🎥 Live Classroom Attendance")
st.caption("Real-time face detection and anonymous participant tracking")

st.divider()

st.info(
    "Allow camera access when your browser asks for permission. "
    "Use the Stop button in the camera panel to end the session."
)

ctx = webrtc_streamer(
    key="classroom-camera",
    mode=WebRtcMode.SENDRECV,
    video_processor_factory=WebcamProcessor,
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    async_processing=True
)

st.divider()

st.subheader("📊 Live Session Information")

if ctx.video_processor:
    processor = ctx.video_processor

    participants = processor.participants.copy()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Detected Participants", len(participants))

    with col2:
        st.metric(
            "Currently Visible Faces",
            sum(
                1 for data in participants.values()
                if __import__("time").time() - data["last_seen"] <= 2.0
            )
        )

    if participants:
        rows = []

        for pid, data in participants.items():
            rows.append({
                "Participant ID": pid,
                "First Seen": data["first_seen"].strftime("%H:%M:%S"),
                "Visible Duration": round(data["duration"], 2),
                "Status": (
                    "Present"
                    if data["duration"] >= 5
                    else "Insufficient Presence"
                )
            })

        st.dataframe(rows, use_container_width=True, hide_index=True)

    else:
        st.warning("No participants detected yet.")

    st.divider()

    if st.button(
        "💾 Save Attendance",
        disabled=not ctx.state.playing or not participants,
        use_container_width=True
    ):
        save_attendance(participants)
        st.success("Attendance saved successfully!")
        st.rerun()

else:
    st.info("Start the camera to begin attendance tracking.")

st.caption(
    "Participant IDs are anonymous tracking labels, "
    "not verified student identities."
)
