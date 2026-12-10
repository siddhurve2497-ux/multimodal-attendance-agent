
import streamlit as st
import sys
import pandas as pd
from pathlib import Path

# ---------------- PROJECT SETUP ----------------
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database.db import (
    create_table,
    add_student,
    get_students,
    delete_student
)

st.set_page_config(
    page_title="Student Management | Classroom Intelligence",
    page_icon="🎓",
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

.student-card {
    background: linear-gradient(145deg, #17243D, #111A2E);
    border: 1px solid rgba(91,155,255,.20);
    border-radius: 15px;
    padding: 17px;
    margin-bottom: 12px;
}

.student-name {
    color: #F4F7FC;
    font-size: 17px;
    font-weight: 700;
}

.student-detail {
    color: #AAB8D0;
    font-size: 13px;
    margin-top: 7px;
}

.section-note {
    color: #8FA5C8;
    font-size: 13px;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(110deg, #347CEB, #765CE0);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    border: 1px solid #9BC0FF;
    color: white;
}

hr {
    border-color: rgba(148,163,184,.18);
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATABASE ----------------
create_table()

# ---------------- PAGE HEADER ----------------
st.markdown("## 🎓 Student Management")
st.caption("CLASSROOM INTELLIGENCE  /  STUDENT DIRECTORY")

st.markdown("""
Manage student registrations, academic details
and student records from one centralized workspace.
""")

st.divider()

# ---------------- LOAD STUDENTS ----------------
students = get_students()

# ---------------- OVERVIEW ----------------
st.markdown("### 📊 Student Overview")

total_students = len(students) if students else 0

if students:
    departments = {student[3] for student in students}
    years = {student[4] for student in students}
else:
    departments = set()
    years = set()

c1, c2, c3 = st.columns(3)

c1.metric("Total Students", total_students)
c2.metric("Departments", len(departments))
c3.metric("Academic Years", len(years))

st.divider()

# ---------------- REGISTER STUDENT ----------------
st.markdown("### ➕ Register New Student")
st.markdown(
    '<p class="section-note">Enter the student information below to create a new record.</p>',
    unsafe_allow_html=True
)

with st.form("student_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input(
            "Student Name",
            placeholder="Enter full name"
        )

        roll_number = st.text_input(
            "Roll Number",
            placeholder="Enter unique roll number"
        )

        department = st.selectbox(
            "Department",
            [
                "Computer Science",
                "Information Technology",
                "Electronics",
                "Mechanical",
                "Other"
            ]
        )

    with col2:
        year = st.selectbox(
            "Academic Year",
            ["1st Year", "2nd Year", "3rd Year", "4th Year"]
        )

        email = st.text_input(
            "Email Address",
            placeholder="student@example.com"
        )

    submitted = st.form_submit_button(
        "➕ Register Student",
        use_container_width=True
    )

    if submitted:

        if not name.strip() or not roll_number.strip():
            st.error("Please enter both student name and roll number.")

        else:
            try:
                success = add_student(
                    roll_number.strip(),
                    name.strip(),
                    department,
                    year,
                    email.strip()
                )

                if success:
                    st.success("Student registered successfully!")
                    st.rerun()
                else:
                    st.error("This roll number already exists.")

            except Exception as e:
                st.error(f"Unable to register student: {e}")

st.divider()

# ---------------- STUDENT DIRECTORY ----------------
st.markdown("### 📋 Registered Students")
st.markdown(
    '<p class="section-note">View, search and manage registered student records.</p>',
    unsafe_allow_html=True
)

# Reload students after registration
students = get_students()

if students:

    search_col, filter_col = st.columns([2, 1])

    with search_col:
        search = st.text_input(
            "🔍 Search Student",
            placeholder="Search by name or roll number"
        )

    with filter_col:
        department_options = ["All"] + sorted(
            {student[3] for student in students}
        )

        selected_department = st.selectbox(
            "Filter Department",
            department_options
        )

    # Convert database rows to display records
    records = []

    for student in students:
        records.append({
            "Roll Number": student[1],
            "Student Name": student[2],
            "Department": student[3],
            "Academic Year": student[4],
            "Email": student[5]
        })

    df = pd.DataFrame(records)

    filtered_df = df.copy()

    if search:
        filtered_df = filtered_df[
            filtered_df["Student Name"].str.contains(
                search, case=False, na=False
            )
            |
            filtered_df["Roll Number"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    if selected_department != "All":
        filtered_df = filtered_df[
            filtered_df["Department"] == selected_department
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} registered students."
    )

    # ---------------- DELETE STUDENT ----------------
    st.divider()
    st.markdown("### 🗑️ Remove Student")

    st.warning(
        "Deleting a student removes their record from the student database."
    )

    roll_numbers = [student[1] for student in students]

    selected_roll = st.selectbox(
        "Select student roll number to delete",
        roll_numbers
    )

    if st.button(
        "🗑️ Delete Selected Student",
        use_container_width=True
    ):
        try:
            delete_student(selected_roll)
            st.success(f"Student {selected_roll} deleted successfully!")
            st.rerun()

        except Exception as e:
            st.error(f"Unable to delete student: {e}")

else:
    st.info(
        "No students registered yet. Register your first student using the form above."
    )

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Classroom Intelligence · Student Management · Local Database"
)
