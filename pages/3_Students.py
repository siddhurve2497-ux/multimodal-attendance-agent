
import streamlit as st
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database.db import (
    create_table,
    add_student,
    get_students,
    delete_student
)

st.set_page_config(
    page_title="Student Management",
    page_icon="🎓",
    layout="wide"
)

# Create database table
create_table()

st.title("🎓 Student Management")
st.write("Register and manage student records.")

st.divider()

# Add student section
st.subheader("➕ Register New Student")

with st.form("student_form"):

    name = st.text_input("Student Name")
    roll_number = st.text_input("Roll Number")
    department = st.selectbox(
        "Department",
        ["Computer Science", "Information Technology",
         "Electronics", "Mechanical", "Other"]
    )
    year = st.selectbox(
        "Academic Year",
        ["1st Year", "2nd Year", "3rd Year", "4th Year"]
    )
    email = st.text_input("Email Address")

    submitted = st.form_submit_button("Add Student")

    if submitted:
        if not name.strip() or not roll_number.strip():
            st.error("Please enter student name and roll number.")

        else:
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

st.divider()

# Display students
st.subheader("📋 Registered Students")

students = get_students()

if students:

    st.metric("Total Registered Students", len(students))

    for student in students:
        st.write(
            f"**{student[2]}** | {student[1]} | "
            f"{student[3]} | {student[4]} | {student[5]}"
        )

    st.divider()

    # Delete student
    st.subheader("🗑️ Delete Student")

    roll_numbers = [student[1] for student in students]

    selected_roll = st.selectbox(
        "Select Roll Number",
        roll_numbers
    )

    if st.button("Delete Selected Student"):
        delete_student(selected_roll)
        st.success("Student deleted successfully!")
        st.rerun()

else:
    st.info("No students registered yet. Add your first student above.")
