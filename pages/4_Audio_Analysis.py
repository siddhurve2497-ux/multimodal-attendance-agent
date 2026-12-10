
import streamlit as st
import numpy as np
import wave
import io
import plotly.graph_objects as go

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Audio Analysis | Classroom Intelligence",
    page_icon="🎤",
    layout="wide"
)

# ---------------- DESIGN SYSTEM ----------------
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

.audio-card {
    background: linear-gradient(145deg, #17243D, #111A2E);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 15px;
}

.audio-label {
    color: #8FA5C8;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 700;
}

.audio-heading {
    color: #F4F7FC;
    font-size: 19px;
    font-weight: 700;
    margin-top: 8px;
}

.info-panel {
    background: rgba(91,155,255,.08);
    border: 1px solid rgba(91,155,255,.22);
    border-radius: 13px;
    padding: 15px;
    color: #C5D8F5;
    line-height: 1.6;
}

div[data-testid="stFileUploader"] {
    background: #111A2E;
    border: 1px dashed rgba(91,155,255,.45);
    border-radius: 14px;
    padding: 12px;
}

hr {
    border-color: rgba(148,163,184,.18);
}
</style>
""", unsafe_allow_html=True)

# ---------------- PAGE HEADER ----------------
st.markdown("## 🎤 Classroom Audio Analysis")
st.caption("CLASSROOM INTELLIGENCE / AUDIO SIGNAL MONITORING")

st.markdown("""
Analyze classroom recordings, visualize sound patterns
and monitor audio activity over time.
""")

st.divider()

# ---------------- UPLOAD SECTION ----------------
st.markdown("### 📁 Upload Audio Recording")

st.markdown("""
<div class="info-panel">
<b>Audio analysis instructions</b><br>
1. Upload a classroom recording in WAV format.<br>
2. Play the uploaded recording if required.<br>
3. Review the audio statistics and waveform.<br>
4. Explore sound activity throughout the recording.
</div>
""", unsafe_allow_html=True)

st.write("")

audio_file = st.file_uploader(
    "Choose a classroom audio recording",
    type=["wav"],
    help="Currently supported format: WAV"
)

# ---------------- AUDIO ANALYSIS ----------------
if audio_file is not None:

    st.success("Audio uploaded successfully!")

    st.markdown("### ▶️ Audio Playback")
    st.audio(audio_file)

    try:
        audio_bytes = audio_file.getvalue()

        with wave.open(io.BytesIO(audio_bytes), "rb") as audio:
            channels = audio.getnchannels()
            sample_rate = audio.getframerate()
            sample_width = audio.getsampwidth()
            frame_count = audio.getnframes()
            frames = audio.readframes(frame_count)

        # Read WAV samples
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
            st.error("This WAV sample format is not supported.")
            st.stop()

        # Convert stereo audio to mono
        if channels > 1:
            samples = samples.reshape(-1, channels).mean(axis=1)

        if len(samples) == 0 or sample_rate <= 0:
            st.error("The uploaded audio contains no usable samples.")
            st.stop()

        duration = len(samples) / sample_rate

        # ---------------- SOUND ACTIVITY ----------------
        chunk_size = sample_rate
        activity = []

        for i in range(0, len(samples), chunk_size):
            chunk = samples[i:i + chunk_size]

            if len(chunk) > 0:
                level = np.sqrt(np.mean(chunk ** 2))
                activity.append(float(level))

        average_level = float(np.mean(activity))

        # ---------------- AUDIO OVERVIEW ----------------
        st.divider()
        st.markdown("### 📊 Audio Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Audio Duration",
            f"{duration:.2f} sec"
        )

        col2.metric(
            "Average Sound Level",
            f"{average_level:.2f}"
        )

        col3.metric(
            "Sample Rate",
            f"{sample_rate:,} Hz"
        )

        st.divider()

        # ---------------- RECORDING INFORMATION ----------------
        st.markdown("### 🔍 Recording Information")

        info1, info2, info3 = st.columns(3)

        with info1:
            st.markdown("""
            <div class="audio-card">
                <div class="audio-label">Audio Channels</div>
                <div class="audio-heading">Recording Format</div>
            </div>
            """, unsafe_allow_html=True)
            st.write(f"**{channels} channel(s)**")

        with info2:
            st.markdown("""
            <div class="audio-card">
                <div class="audio-label">Sample Width</div>
                <div class="audio-heading">Bit Depth</div>
            </div>
            """, unsafe_allow_html=True)
            st.write(f"**{sample_width * 8}-bit**")

        with info3:
            st.markdown("""
            <div class="audio-card">
                <div class="audio-label">Recording Length</div>
                <div class="audio-heading">Total Samples</div>
            </div>
            """, unsafe_allow_html=True)
            st.write(f"**{frame_count:,}**")

        # ---------------- CHART THEME ----------------
        chart_layout = dict(
            template="plotly_dark",
            paper_bgcolor="#111A2E",
            plot_bgcolor="#111A2E",
            font=dict(color="#D5E1F6"),
            margin=dict(l=20, r=20, t=55, b=30)
        )

        # ---------------- WAVEFORM ----------------
        st.divider()
        st.markdown("### 📈 Audio Waveform")

        time_axis = np.arange(len(samples)) / sample_rate

        # Limit chart points for better performance
        step = max(1, len(samples) // 5000)

        waveform_fig = go.Figure()

        waveform_fig.add_trace(
            go.Scatter(
                x=time_axis[::step],
                y=samples[::step],
                mode="lines",
                name="Audio Signal",
                line=dict(
                    color="#5B9BFF",
                    width=1
                )
            )
        )

        waveform_fig.update_layout(
            **chart_layout,
            title="Audio Signal Amplitude",
            xaxis_title="Time (seconds)",
            yaxis_title="Sound Amplitude"
        )

        st.plotly_chart(
            waveform_fig,
            width="stretch"
        )

        # ---------------- SOUND ACTIVITY CHART ----------------
        st.divider()
        st.markdown("### 🔊 Sound Activity Over Time")

        activity_fig = go.Figure()

        activity_fig.add_trace(
            go.Bar(
                x=list(range(len(activity))),
                y=activity,
                name="Sound Level",
                marker=dict(color="#9B7BFF")
            )
        )

        activity_fig.update_layout(
            **chart_layout,
            title="Sound Level Per Second",
            xaxis_title="Time (seconds)",
            yaxis_title="Sound Level"
        )

        st.plotly_chart(
            activity_fig,
            width="stretch"
        )

        # ---------------- AUDIO INSIGHTS ----------------
        st.divider()
        st.markdown("### 💡 Audio Insights")

        st.markdown(f"""
        <div class="info-panel">
            <b>Recording Summary</b><br>
            • Recording duration: {duration:.2f} seconds<br>
            • Average sound level: {average_level:.2f}<br>
            • Audio sample rate: {sample_rate:,} Hz<br>
            • Sound activity intervals: {len(activity)}
        </div>
        """, unsafe_allow_html=True)

        st.info(
            "Higher amplitude values indicate louder sound. "
            "This page measures sound activity only. It does not "
            "perform speech recognition, identify speakers or "
            "determine classroom engagement."
        )

    except Exception as e:
        st.error(f"Could not analyze this audio file: {e}")

else:
    st.info("Upload a WAV audio file to begin classroom audio analysis.")

    st.markdown("""
    <div class="audio-card">
        <div class="audio-label">Waiting for Recording</div>
        <div class="audio-heading">🎙️ Audio Analysis Workspace</div>
        <p>Upload a WAV recording to view its waveform,
        sound levels and technical information.</p>
    </div>
    """, unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Classroom Intelligence · Audio Analysis · Local Signal Processing"
)
