
import streamlit as st
import json
from pathlib import Path

st.set_page_config(
    page_title="Settings",
    page_icon="⚙️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
SETTINGS_FILE = CONFIG_DIR / "settings.json"

CONFIG_DIR.mkdir(exist_ok=True)

# Default settings
default_settings = {
    "minimum_duration": 5,
    "camera_index": 0
}

# Load saved settings
if SETTINGS_FILE.exists():
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)
    except (json.JSONDecodeError, OSError):
        settings = default_settings.copy()
else:
    settings = default_settings.copy()

st.title("⚙️ Application Settings")
st.write("Configure your classroom attendance system.")

st.divider()

# Attendance settings
st.subheader("📋 Attendance Configuration")

minimum_duration = st.slider(
    "Minimum presence duration (seconds)",
    min_value=1,
    max_value=60,
    value=int(settings.get("minimum_duration", 5)),
    help="Minimum estimated visible duration required to mark a participant Present."
)

st.info(
    f"Participants must be detected for at least "
    f"{minimum_duration} seconds to qualify as Present."
)

st.divider()

# Camera settings
st.subheader("📷 Camera Configuration")

camera_index = st.selectbox(
    "Select camera",
    options=[0, 1, 2, 3],
    index=[0, 1, 2, 3].index(
        int(settings.get("camera_index", 0))
    ) if int(settings.get("camera_index", 0)) in [0, 1, 2, 3] else 0,
    format_func=lambda x: f"Camera {x}"
)

st.caption(
    "Camera 0 is usually your laptop's built-in camera. "
    "Other numbers may represent external cameras."
)

st.divider()

# Save settings
if st.button("💾 Save Settings"):

    new_settings = {
        "minimum_duration": minimum_duration,
        "camera_index": camera_index
    }

    try:
        with open(SETTINGS_FILE, "w") as file:
            json.dump(new_settings, file, indent=4)

        st.success("Settings saved successfully!")

    except OSError as e:
        st.error(f"Could not save settings: {e}")

st.divider()

# Application information
st.subheader("ℹ️ Application Information")

col1, col2 = st.columns(2)

with col1:
    st.write("**Application:** Multimodal Attendance & Engagement Agent")
    st.write("**Interface:** Streamlit")
    st.write("**Database:** SQLite")

with col2:
    st.write("**Computer Vision:** OpenCV")
    st.write("**Audio Analysis:** Python")
    st.write("**Reports:** PDF and CSV")

st.divider()

# Privacy information
st.subheader("🔒 Privacy & Data Storage")

st.write("""
- Attendance records are stored in the local project folder.
- Student details are stored in a local SQLite database.
- Audio recordings are analyzed when uploaded.
- Face tracking uses anonymous participant IDs.
- The current system does not identify students by their real faces.
""")

st.warning(
    "Camera index and minimum duration are saved as configuration. "
    "They will affect the detection system after we connect these "
    "settings to its processing code."
)

st.caption("Multimodal Attendance & Engagement Agent | Project Settings")
