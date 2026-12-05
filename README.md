# 🎓 Multimodal Attendance & Engagement Agent

An AI-assisted classroom monitoring and analytics platform that combines computer vision, audio signal analysis, and data-driven teaching suggestions.

## 📌 Project Overview

The **Multimodal Attendance & Engagement Agent** is designed to support classroom attendance management and activity analysis through a web-based dashboard.

The system uses webcam-based face detection and anonymous participant tracking to estimate visible duration. It also provides classroom audio analysis, attendance reports, student management, and rule-based teaching suggestions.

## ✨ Features

- **Dashboard:** View classroom attendance statistics and visual analytics.
- **Live Attendance:** Detect faces through a webcam and assign anonymous participant IDs.
- **Student Management:** Register and manage student information.
- **Audio Analysis:** Upload WAV recordings and visualize sound activity.
- **Engagement Analytics:** Explore attendance duration and classroom audio indicators.
- **AI Teaching Assistant:** Generate rule-based teaching suggestions from available classroom indicators.
- **Reports & Export:** Generate attendance reports in CSV and PDF formats.
- **Settings:** Configure attendance duration and camera preferences.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Web Interface | Streamlit |
| Computer Vision | OpenCV |
| Data Analysis | Pandas, NumPy |
| Visualizations | Plotly |
| Webcam Integration | Streamlit-WebRTC |
| Database | SQLite |
| Audio Processing | Python, SoundFile |
| PDF Reports | ReportLab |

## 📂 Project Structure

```text
Multimodal_Attendance_Agent/
│
├── attendance/
│   ├── attendance.py
│   ├── detection.py
│   └── webcam_processor.py
│
├── audio/
├── agent/
├── config/
├── dashboard/
├── database/
├── data/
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
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```

### 2. Open the project folder

```bash
cd YOUR_REPOSITORY
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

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

## 📊 Attendance Method

The system uses Haar Cascade face detection and proximity-based participant tracking.

- Each tracked participant receives an anonymous ID.
- Visible duration is estimated during the session.
- Attendance status is determined using the configured minimum duration.
- The default attendance threshold is configurable through Settings.

**Note:** This prototype does not identify a person's real-world identity. Face tracking and visible-duration measurements are estimates and may be affected by camera position, lighting, occlusion, and movement.

## 🔐 Privacy and Data Handling

- Participant tracking uses anonymous IDs.
- Student information is stored locally using SQLite.
- Attendance records are stored as CSV files.
- Audio recordings are analyzed when uploaded.
- Personal recordings and student data should not be committed to a public repository.

## 🚧 Project Status

This project is an actively developed prototype.

Some capabilities, including engagement interpretation and teaching suggestions, use basic indicators and rule-based logic. They should not be interpreted as reliable measurements of attention, understanding, or learning.

## 👩‍💻 Author

**Project:** Multimodal Attendance & Engagement Agent

**Purpose:** Academic project and practical exploration of computer vision, audio analysis, and classroom analytics.

---

⭐ If you find this project interesting, feel free to explore the repository and its features.