
import cv2
import time
import json
from pathlib import Path
from datetime import datetime

from attendance.attendance import save_attendance


# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent
SETTINGS_FILE = BASE_DIR / "config" / "settings.json"


def get_camera_index():

    camera_index = 0

    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r") as file:
                settings = json.load(file)

            camera_index = int(settings.get("camera_index", 0))

        except (ValueError, TypeError, OSError, json.JSONDecodeError):
            pass

    return camera_index


def start_camera():

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    # Read camera number from Settings
    camera_index = get_camera_index()

    print("Selected Camera:", camera_index)

    camera = cv2.VideoCapture(camera_index)

    if not camera.isOpened():
        print("Camera not found! Check camera settings.")
        return None

    participants = {}

    next_id = 1
    MAX_DISTANCE = 100
    MAX_MISSING_TIME = 2.0

    print("Participant Tracking Started!")
    print("Press Q to exit")

    while True:

        success, frame = camera.read()

        if not success:
            break

        current_time = time.time()

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(40, 40)
        )

        detected_centers = []

        for (x, y, w, h) in faces:
            center = (x + w // 2, y + h // 2)
            detected_centers.append((center, (x, y, w, h)))

        used_ids = set()

        for center, (x, y, w, h) in detected_centers:

            best_id = None
            min_distance = MAX_DISTANCE

            for pid, data in participants.items():

                if pid in used_ids:
                    continue

                if current_time - data["last_seen"] > MAX_MISSING_TIME:
                    continue

                old_x, old_y = data["center"]

                distance = (
                    (center[0] - old_x) ** 2 +
                    (center[1] - old_y) ** 2
                ) ** 0.5

                if distance < min_distance:
                    min_distance = distance
                    best_id = pid

            if best_id is None:

                best_id = f"P{next_id:03d}"
                next_id += 1

                participants[best_id] = {
                    "center": center,
                    "first_seen": datetime.now(),
                    "last_seen": current_time,
                    "duration": 0.0
                }

            else:

                data = participants[best_id]

                gap = current_time - data["last_seen"]
                data["duration"] += min(gap, 0.5)

                data["center"] = center
                data["last_seen"] = current_time

            used_ids.add(best_id)

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                best_id,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        cv2.putText(
            frame,
            f"Participants: {len(faces)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.imshow("Multimodal Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    print("\nPARTICIPANT SESSION REPORT")
    print("-" * 40)

    for pid, data in participants.items():

        print("Participant ID:", pid)
        print("First Seen:", data["first_seen"].strftime("%H:%M:%S"))
        print(
            "Estimated Visible Duration:",
            round(data["duration"], 2),
            "seconds"
        )
        print("-" * 40)

    return participants


if __name__ == "__main__":

    participants = start_camera()

    if participants:
        save_attendance(participants)
