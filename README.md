# 🎓 Multimodal Attendance & Engagement Agent

An AI-assisted classroom monitoring and analytics platform built using **Python, Streamlit, OpenCV, and audio processing**.

The project aims to support classroom attendance tracking, participant monitoring, audio analysis, engagement insights, and classroom reporting through a web-based dashboard.

---

## 📌 Project Overview

The **Multimodal Attendance & Engagement Agent** is a modular classroom intelligence prototype that combines computer vision, audio signal processing, and data analytics.

It uses webcam-based face detection and anonymous participant tracking to estimate visible duration. It also provides modules for student management, classroom audio analysis, engagement analytics, AI-assisted suggestions, and report generation.

> **Note:** Attendance is estimated using anonymous face tracking. The current implementation does not identify students by their real faces.

## ✨ Features

The application contains eight main modules:

| Module | Description |
|---|---|
| 📊 Dashboard | Classroom attendance statistics and visual analytics |
| 📷 Live Attendance | Webcam-based face detection and anonymous participant tracking |
| 👨‍🎓 Student Management | Student record management |
| 🎙️ Audio Analysis | Classroom audio analysis module |
| 📈 Engagement Analytics | Classroom engagement analysis module |
| 🤖 AI Assistant | AI-assisted classroom insights and suggestions |
| 📄 Reports | Attendance summaries and CSV/PDF report generation |
| ⚙️ Settings | Attendance threshold and camera configuration |

## 🛠️ Technology Stack

- **Programming Language:** Python
- **Frontend / Dashboard:** Streamlit
- **Computer Vision:** OpenCV
- **Video Streaming:** Streamlit-WebRTC
- **Data Processing:** Pandas
- **Data Visualization:** Plotly
- **Database:** SQLite
- **Audio Processing:** Python audio-processing libraries
- **Reports:** CSV and PDF generation

## 📁 Project Structure

```text
Multimodal_Attendance_Agent/
│
├── agent/
├── assets/
├── attendance/
│   ├── attendance.py
│   ├── detection.py
│   └── webcam_processor.py
│
├── audio/
├── config/
├── dashboard/
│   └── analytics.py
│
├── database/
│   └── db.py
│
├── data/
│
├── engagement/
│
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Live_Attendance.py
│   ├── 3_Students.py
│   ├── 4_Audio_Analysis.py
│   ├── 5_Engagement_Analytics.py
│   ├── 6_AI_Assistant.py
│   ├── 7_Reports.py
│   └── 8_Settings.py
│
├── utils/
├── app.py
├── record_audio.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/siddhurve2497-ux/multimodal-attendance-agent.git
```

### 2. Open the project folder

```bash
cd multimodal-attendance-agent
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📷 Application Screenshots

Screenshots of the dashboard, live attendance, student management, audio analysis, engagement analytics, AI assistant, reports, and settings will be added here.

## 🔐 Privacy and Data Handling

- Participant tracking uses anonymous IDs.
- The current face detection implementation does not perform facial identity recognition.
- Attendance records and student databases are intended to remain local.
- Personal attendance records, local databases, audio recordings, and credentials are excluded from Git using `.gitignore`.

## 🚀 Future Improvements

- Improve participant tracking accuracy.
- Integrate more advanced audio signal analysis.
- Develop more reliable engagement measurement.
- Improve AI-assisted teaching recommendations.
- Add authentication and role-based access.
- Improve report customization.
- Explore secure deployment options.

## 👨‍💻 Author

**GitHub:** [siddhurve2497-ux](https://github.com/siddhurve2497-ux)

**Project:** Multimodal Attendance & Engagement Agent

---

⭐ If you find this project interesting, consider giving the repository a star!