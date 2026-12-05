
import streamlit as st

st.set_page_config(
    page_title="Multimodal Attendance Agent",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #10131c;
}
.block-container {
    padding-top: 3rem;
}
.hero {
    padding: 35px;
    border-radius: 18px;
    background: linear-gradient(120deg, #202b45, #34305a);
    color: white;
}
.hero h1 {
    font-size: 38px;
}
.hero p {
    font-size: 17px;
    color: #d7dced;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🎓 Multimodal Attendance & Engagement Agent</h1>
    <p>
        An intelligent classroom monitoring platform combining
        computer vision, audio analysis and AI-based insights.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")
st.subheader("Welcome to your Classroom Intelligence Platform")

st.write(
    "Monitor classroom attendance, analyse engagement "
    "and generate useful insights through one platform."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.info("📊 Attendance Management")
    st.write("Monitor participant attendance and view records.")

with col2:
    st.info("🎥 Computer Vision")
    st.write("Detect faces and track classroom presence.")

with col3:
    st.info("🤖 AI Insights")
    st.write("Prepare for intelligent classroom recommendations.")

st.divider()

st.subheader("Project Modules")

st.markdown("""
Use the navigation menu on the left to access:

- **Dashboard:** Attendance statistics and analytics.
- **Live Attendance:** Classroom attendance monitoring.
- **Audio Analysis:** Future audio-analysis module.
- **Engagement Analytics:** Future engagement-analysis module.
- **AI Assistant:** Future teaching recommendations.
- **Reports:** Future report management.
""")

st.caption("Multimodal Attendance Agent | Project Prototype")
