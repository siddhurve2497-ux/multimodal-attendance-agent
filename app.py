from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Classroom Intelligence | Multimodal Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Design system ----------
st.markdown(
    """
    <style>
    :root {
        --bg: #0B1020;
        --panel: #111A2E;
        --panel-2: #151F36;
        --line: rgba(148, 163, 184, .16);
        --muted: #9AA9C2;
        --text: #F4F7FC;
        --blue: #5B9BFF;
        --violet: #9B7BFF;
        --teal: #42D6C5;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 8% 0%, rgba(60, 105, 190, .16), transparent 34%),
          radial-gradient(ellipse at 92% 8%, rgba(128, 83, 210, .13), transparent 30%),
          var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(11,16,32,.72); }
    [data-testid="stSidebar"] {
        background: #0D1527;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #B7C4D9;
    }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1440px; }
    h1, h2, h3 { color: var(--text) !important; letter-spacing: -.025em; }
    p, li { color: #B7C4D9; }
    a { color: #8CB8FF !important; }
    .brand {
        display:flex; align-items:center; gap:12px; margin: 4px 0 26px;
    }
    .brand-mark {
        width:42px; height:42px; display:flex; align-items:center; justify-content:center;
        border-radius:14px; font-size:22px;
        background:linear-gradient(135deg, #397CEB, #875CE8);
        box-shadow:0 8px 28px rgba(73,116,225,.25);
    }
    .brand-name { font-size:15px; font-weight:750; color:#F4F7FC; line-height:1.2; }
    .brand-sub { font-size:11px; color:#8293B0; margin-top:4px; letter-spacing:.08em; text-transform:uppercase; }
    .eyebrow {
        color:#8CB8FF; text-transform:uppercase; letter-spacing:.16em;
        font-size:11px; font-weight:750; margin-bottom:10px;
    }
    .hero {
        position:relative; overflow:hidden; padding:34px 36px; border-radius:24px;
        border:1px solid rgba(132,164,230,.22);
        background:linear-gradient(115deg, rgba(35,73,139,.72), rgba(67,49,125,.68)),
                   linear-gradient(135deg, #142747, #211B42);
        box-shadow:0 18px 55px rgba(0,0,0,.18);
    }
    .hero:after {
        content:""; position:absolute; width:270px; height:270px; right:-55px; top:-125px;
        border-radius:50%; border:1px solid rgba(255,255,255,.13);
        box-shadow:0 0 0 28px rgba(255,255,255,.025), 0 0 0 58px rgba(255,255,255,.02);
    }
    .hero h1 { font-size: clamp(28px, 3.4vw, 43px); line-height:1.12; margin:0 0 12px; }
    .hero p { color:#D5E1F6; font-size:15px; max-width:720px; line-height:1.65; margin:0; }
    .hero-tag {
        display:inline-block; border:1px solid rgba(255,255,255,.22);
        background:rgba(255,255,255,.08); color:#EAF1FF; border-radius:999px;
        padding:6px 11px; font-size:11px; font-weight:700; margin-bottom:18px;
        letter-spacing:.08em; text-transform:uppercase;
    }
    .section-head { margin:30px 0 14px; }
    .section-head p { color:var(--muted); margin-top:-7px; font-size:13px; }
    .metric {
        background:linear-gradient(145deg, rgba(21,31,54,.98), rgba(15,24,42,.98));
        border:1px solid var(--line); border-radius:18px; padding:18px 19px;
        min-height:116px;
    }
    .metric-label { color:#93A4BF; font-size:12px; font-weight:650; }
    .metric-value { color:#F4F7FC; font-size:29px; font-weight:780; margin-top:9px; }
    .metric-note { color:#7185A5; font-size:11px; margin-top:3px; }
    .module {
        background:linear-gradient(145deg, rgba(21,31,54,.96), rgba(15,24,42,.96));
        border:1px solid var(--line); border-radius:18px; padding:19px 19px 16px;
        min-height:158px; transition:all .2s ease;
    }
    .module-icon {
        width:38px; height:38px; display:flex; align-items:center; justify-content:center;
        border-radius:12px; background:rgba(91,155,255,.13); font-size:19px; margin-bottom:13px;
    }
    .module-title { color:#F3F6FC; font-weight:720; font-size:15px; margin-bottom:6px; }
    .module-desc { color:#98A9C3; font-size:12px; line-height:1.55; min-height:38px; }
    .status-pill {
        display:inline-block; border-radius:999px; padding:5px 9px; margin-top:12px;
        color:#A8C8FF; background:rgba(91,155,255,.10); font-size:10px; font-weight:700;
        letter-spacing:.04em;
    }
    .note {
        border:1px solid rgba(66,214,197,.2); background:rgba(66,214,197,.06);
        border-radius:15px; padding:15px 17px; color:#BBD7D7; font-size:12px; line-height:1.6;
    }
    div.stButton > button, div.stLinkButton > a {
        border-radius:10px; border:1px solid rgba(116,158,238,.34);
        background:linear-gradient(110deg, #347CEB, #6C61D9);
        color:white; font-weight:700; padding:.55rem 1rem;
    }
    div.stButton > button:hover { border-color:#9BC0FF; color:white; }
    hr { border-color:var(--line); }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar brand ----------
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
          <div class="brand-mark">🎓</div>
          <div>
            <div class="brand-name">Classroom Intelligence</div>
            <div class="brand-sub">Multimodal Agent</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("WORKSPACE")
    st.markdown("Use the pages below to navigate the platform.")
    st.divider()
    st.caption("PROJECT")
    st.markdown("**Multimodal Attendance & Engagement Agent**")
    st.caption("Local prototype · Streamlit")

# ---------- Hero ----------
st.markdown(
    """
    <div class="hero">
      <div class="hero-tag">Classroom intelligence platform</div>
      <h1>Understand your classroom.<br>Make every session count.</h1>
      <p>
        A unified workspace for attendance monitoring, classroom signal analysis
        and data-driven teaching insights — built with Python, computer vision
        and Streamlit.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-head"><h3>Workspace overview</h3><p>A quick view of the platform modules and project capabilities.</p></div>', unsafe_allow_html=True)

# These are module counts, not live classroom measurements.
c1, c2, c3, c4 = st.columns(4)
metrics = [
    ("08", "Platform modules", "Organized workspace"),
    ("02", "Core interfaces", "Dashboard + live camera"),
    ("01", "Vision pipeline", "Anonymous face tracking"),
    ("LOCAL", "Data approach", "Prototype-first workflow"),
]
for col, (value, label, note) in zip([c1, c2, c3, c4], metrics):
    with col:
        st.markdown(
            f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-head"><h3>Explore modules</h3><p>Open a workspace area from the navigation sidebar.</p></div>', unsafe_allow_html=True)

modules = [
    ("📊", "Dashboard", "Attendance summaries, trends and visual analytics.", "pages/1_Dashboard.py"),
    ("📷", "Live Attendance", "Webcam-based face detection and anonymous tracking.", "pages/2_Live_Attendance.py"),
    ("👥", "Student Management", "Maintain student records and roster information.", "pages/3_Students.py"),
    ("🎙️", "Audio Analysis", "Inspect classroom audio and speech activity.", "pages/4_Audio_Analysis.py"),
    ("📈", "Engagement Analytics", "Review session-level engagement indicators.", "pages/5_Engagement_Analytics.py"),
    ("🤖", "AI Assistant", "Explore teaching suggestions and classroom insights.", "pages/6_AI_Assistant.py"),
    ("📄", "Reports", "Review and export classroom session summaries.", "pages/7_Reports.py"),
    ("⚙️", "Settings", "Configure project preferences and thresholds.", "pages/8_Settings.py"),
]

cols = st.columns(4, gap="medium")
for index, (icon, title, desc, page_path) in enumerate(modules):
    with cols[index % 4]:
        exists = Path(page_path).is_file()
        status = "PAGE AVAILABLE" if exists else "PAGE NOT FOUND"
        st.markdown(
            f'<div class="module"><div class="module-icon">{icon}</div><div class="module-title">{title}</div><div class="module-desc">{desc}</div><div class="status-pill">{status}</div></div>',
            unsafe_allow_html=True,
        )
        if exists:
            st.page_link(page_path, label=f"Open {title}", icon="➡️", use_container_width=True)
        else:
            st.caption(f"Add `{page_path}` to enable this shortcut.")

st.markdown('<div class="section-head"><h3>Platform notes</h3></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="note">
      <b>Privacy and interpretation:</b> the current vision pipeline uses face detection
      and anonymous participant IDs; it does not identify people by name. Attendance
      duration is an estimate based on visible detections and should be validated before
      being used for formal records. Audio, engagement and AI outputs should only be
      described as active when their underlying analysis modules are implemented and tested.
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Multimodal Attendance & Engagement Agent · Project prototype")
