
import csv
import os
import json
from pathlib import Path
from datetime import datetime

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# File locations
ATTENDANCE_FILE = BASE_DIR / "data" / "attendance.csv"
SETTINGS_FILE = BASE_DIR / "config" / "settings.json"


def get_minimum_duration():

    # Default value
    minimum_duration = 5

    # Read saved setting
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r") as file:
                settings = json.load(file)

            minimum_duration = int(
                settings.get("minimum_duration", 5)
            )

        except (ValueError, TypeError, OSError, json.JSONDecodeError):
            pass

    return minimum_duration


def save_attendance(participants):

    os.makedirs(ATTENDANCE_FILE.parent, exist_ok=True)

    file_exists = ATTENDANCE_FILE.is_file()

    session_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    minimum_duration = get_minimum_duration()

    with open(ATTENDANCE_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Participant ID",
                "First Seen",
                "Duration",
                "Status",
                "Session Time"
            ])

        for pid, data in participants.items():

            duration = round(data["duration"], 2)

            if duration >= minimum_duration:
                status = "Present"
            else:
                status = "Insufficient Presence"

            writer.writerow([
                pid,
                data["first_seen"].strftime("%H:%M:%S"),
                duration,
                status,
                session_time
            ])

            print(pid, ":", status)

    print("\nAttendance saved successfully!")
    print("Minimum required duration:", minimum_duration, "seconds")
