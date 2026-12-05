
import streamlit as st
import numpy as np
import wave
import io
import plotly.express as px

st.set_page_config(
    page_title="Audio Analysis",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 Classroom Audio Analysis")
st.write("Upload classroom audio and analyze sound activity.")

st.divider()

audio_file = st.file_uploader(
    "Upload a classroom audio recording",
    type=["wav"]
)

if audio_file is not None:

    st.success("Audio uploaded successfully!")

    st.audio(audio_file)

    try:
        audio_bytes = audio_file.getvalue()

        with wave.open(io.BytesIO(audio_bytes), "rb") as audio:
            channels = audio.getnchannels()
            sample_rate = audio.getframerate()
            sample_width = audio.getsampwidth()
            frames = audio.readframes(audio.getnframes())

        if sample_width == 1:
            samples = np.frombuffer(frames, dtype=np.uint8)
            samples = samples.astype(np.float32) - 128

        elif sample_width == 2:
            samples = np.frombuffer(frames, dtype=np.int16)

        elif sample_width == 4:
            samples = np.frombuffer(frames, dtype=np.int32)

        else:
            st.error("This WAV format is not supported.")
            st.stop()

        samples = samples.astype(np.float32)

        if channels > 1:
            samples = samples.reshape(-1, channels).mean(axis=1)

        duration = len(samples) / sample_rate

        # Calculate sound activity every second
        chunk_size = sample_rate
        activity = []

        for i in range(0, len(samples), chunk_size):
            chunk = samples[i:i + chunk_size]

            if len(chunk) > 0:
                level = np.sqrt(np.mean(chunk ** 2))
                activity.append(level)

        average_level = np.mean(activity)

        col1, col2, col3 = st.columns(3)

        col1.metric("Audio Duration", f"{duration:.2f} sec")
        col2.metric("Average Sound Level", f"{average_level:.2f}")
        col3.metric("Sample Rate", f"{sample_rate} Hz")

        st.divider()

        # Waveform
        st.subheader("📊 Audio Waveform")

        time_axis = np.arange(len(samples)) / sample_rate

        # Limit displayed points for better performance
        step = max(1, len(samples) // 5000)

        fig = px.line(
            x=time_axis[::step],
            y=samples[::step],
            labels={
                "x": "Time (seconds)",
                "y": "Sound Amplitude"
            },
            title="Sound Waveform"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Sound activity
        st.subheader("🔊 Sound Activity Over Time")

        activity_fig = px.bar(
            x=list(range(len(activity))),
            y=activity,
            labels={
                "x": "Time (seconds)",
                "y": "Sound Level"
            },
            title="Sound Level Per Second"
        )

        st.plotly_chart(activity_fig, use_container_width=True)

        st.info(
            "Higher values indicate louder sound. "
            "This is an estimate of sound activity, "
            "not automatic speech recognition."
        )

    except Exception as e:
        st.error(f"Could not analyze this audio file: {e}")

else:
    st.info("Please upload a WAV audio file to begin.")
