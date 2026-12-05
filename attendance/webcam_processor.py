
import cv2
import time
from datetime import datetime
from streamlit_webrtc import VideoProcessorBase

from attendance.attendance import get_minimum_duration


class WebcamProcessor(VideoProcessorBase):

    def __init__(self):

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades +
            "haarcascade_frontalface_default.xml"
        )

        self.participants = {}
        self.next_id = 1

        self.MAX_DISTANCE = 100
        self.MAX_MISSING_TIME = 2.0

        # Read minimum duration from Settings
        self.minimum_duration = get_minimum_duration()

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        current_time = time.time()

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(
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
            min_distance = self.MAX_DISTANCE

            for pid, data in self.participants.items():

                if pid in used_ids:
                    continue

                if current_time - data["last_seen"] > self.MAX_MISSING_TIME:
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

                best_id = f"P{self.next_id:03d}"
                self.next_id += 1

                self.participants[best_id] = {
                    "center": center,
                    "first_seen": datetime.now(),
                    "last_seen": current_time,
                    "duration": 0.0
                }

            else:

                data = self.participants[best_id]

                gap = current_time - data["last_seen"]
                data["duration"] += min(gap, 0.5)

                data["center"] = center
                data["last_seen"] = current_time

            used_ids.add(best_id)

            cv2.rectangle(
                image,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            cv2.putText(
                image,
                best_id,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        cv2.putText(
            image,
            f"Participants: {len(faces)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"Minimum Presence: {self.minimum_duration} sec",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2
        )

        return frame.from_ndarray(image, format="bgr24")
