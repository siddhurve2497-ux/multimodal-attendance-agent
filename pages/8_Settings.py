
import streamlit as st
import json
from pathlib import Path

st.set_page_config(
    page_title="Application Settings",
    page_icon="⚙️",
    layout="wide"
)

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
SETTINGS_FILE = CONFIG_DIR / "settings.json"

CONFIG_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# DEFAULT SETTINGS
# --------------------------------------------------

default_settings = {
    "minimum_duration": 5,
    "camera_index": 0
}

# --------------------------------------------------
# LOAD SETTINGS
# --------------------------------------------------

settings = default_settings.copy()

if SETTINGS_FILE.exists():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved_settings = json.load(file)

        if isinstance(saved_settings, dict):
            settings.update(saved_settings)

    except (json.JSONDecodeError, OSError):
        st.warning(
            "Could not read saved settings. "
            "Default settings are being used."
        )

# Validate settings
try:
    saved_duration = int(settings.get("minimum_duration", 5))
except (TypeError, ValueError):
    saved_duration = 5

saved_duration = max(1, min(60, saved_duration))

try:
    saved_camera = int(settings.get("camera_index", 0))
except (TypeError, ValueError):
    saved_camera = 0

if saved_camera not in [0, 1, 2, 3]:
    saved_camera = 0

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
    margin-top: 25px;
    margin-bottom: 15px;
}

.settings-card {
    background: #111A2E;
    border: 1px solid #263957;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.settings-card h3 {
    color: #FFFFFF;
    font-size: 18px;
    margin-bottom: 10px;
}

.settings-card p {
    color: #AAB8D0;
    font-size: 14px;
    margin-bottom: 5px;
}

.info-label {
    color: #9AA9C2;
    font-size: 13px;
}

.info-value {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 600;
}

.stButton button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 43px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>⚙️ Application Settings</h1>
    <p>
        Configure attendance detection, camera preferences
        and application information.
    </p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# ATTENDANCE SETTINGS
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📋 Attendance Configuration</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="settings-card">
    <h3>⏱️ Minimum Presence Duration</h3>
    <p>
        Set the minimum time a participant must remain
        visible before being marked as Present.
    </p>
</div>
""", unsafe_allow_html=True)

minimum_duration = st.slider(
    "Minimum presence duration (seconds)",
    min_value=1,
    max_value=60,
    value=saved_duration,
    help="Minimum estimated visible duration required to mark a participant Present."
)

if minimum_duration >= 30:
    duration_description = "Longer detection threshold"
elif minimum_duration >= 10:
    duration_description = "Moderate detection threshold"
else:
    duration_description = "Short detection threshold"

st.info(
    f"Current selection: {minimum_duration} seconds. "
    f"{duration_description}."
)

# --------------------------------------------------
# CAMERA SETTINGS
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📷 Camera Configuration</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="settings-card">
    <h3>🎥 Camera Selection</h3>
    <p>
        Choose the camera index used by the attendance system.
    </p>
</div>
""", unsafe_allow_html=True)

camera_options = [0, 1, 2, 3]

camera_index = st.selectbox(
    "Select camera",
    options=camera_options,
    index=camera_options.index(saved_camera),
    format_func=lambda x: f"Camera {x}"
)

st.caption(
    "Camera 0 is usually your laptop's built-in camera. "
    "Other numbers may represent external cameras."
)

# --------------------------------------------------
# CURRENT CONFIGURATION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📌 Configuration Preview</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
    <div class="settings-card">
        <p class="info-label">Minimum Presence Duration</p>
        <div class="info-value">{minimum_duration} seconds</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="settings-card">
        <p class="info-label">Selected Camera</p>
        <div class="info-value">Camera {camera_index}</div>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------
# SAVE SETTINGS
# --------------------------------------------------

st.markdown(
    '<div class="section-title">💾 Save Configuration</div>',
    unsafe_allow_html=True
)

if st.button(
    "💾 Save Settings",
    type="primary",
    use_container_width=True
):

    new_settings = {
        "minimum_duration": minimum_duration,
        "camera_index": camera_index
    }

    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(new_settings, file, indent=4)

        st.success("Settings saved successfully!")

        st.caption(
            f"Configuration saved to: {SETTINGS_FILE}"
        )

    except OSError as e:
        st.error(f"Could not save settings: {e}")

# --------------------------------------------------
# APPLICATION INFORMATION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">ℹ️ Application Information</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="settings-card">
        <h3>🖥️ Application Details</h3>
        <p><b>Application:</b> Multimodal Attendance Agent</p>
        <p><b>Interface:</b> Streamlit</p>
        <p><b>Database:</b> SQLite</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="settings-card">
        <h3>🧠 Technology Stack</h3>
        <p><b>Computer Vision:</b> OpenCV</p>
        <p><b>Audio Analysis:</b> Python</p>
        <p><b>Reports:</b> PDF and CSV</p>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------
# PRIVACY INFORMATION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">🔒 Privacy & Data Storage</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="settings-card">
    <h3>🛡️ Data Privacy</h3>
    <p>• Attendance records are stored in the local project folder.</p>
    <p>• Student details are stored in a local SQLite database.</p>
    <p>• Audio recordings are analyzed when uploaded.</p>
    <p>• Face tracking uses anonymous participant IDs.</p>
    <p>• The current system does not identify students by their real faces.</p>
</div>
""", unsafe_allow_html=True)

st.warning(
    "Important: These settings are saved in config/settings.json. "
    "They will affect camera processing and attendance detection "
    "only after the corresponding processing modules read this file."
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Classroom Intelligence | Multimodal Attendance & Engagement Agent"
)
