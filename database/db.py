
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "database" / "students.db"


def connect_db():
    return sqlite3.connect(DB_FILE)


def create_table():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT,
            year TEXT,
            email TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_student(roll_number, name, department, year, email):
    conn = connect_db()

    try:
        conn.execute("""
            INSERT INTO students
            (roll_number, name, department, year, email)
            VALUES (?, ?, ?, ?, ?)
        """, (roll_number, name, department, year, email))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_students():
    conn = connect_db()

    students = conn.execute("""
        SELECT * FROM students ORDER BY id DESC
    """).fetchall()

    conn.close()
    return students


def delete_student(roll_number):
    conn = connect_db()

    conn.execute(
        "DELETE FROM students WHERE roll_number = ?",
        (roll_number,)
    )

    conn.commit()
    conn.close()
