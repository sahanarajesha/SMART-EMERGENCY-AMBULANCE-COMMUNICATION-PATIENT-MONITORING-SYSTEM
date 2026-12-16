
import cv2
import mediapipe as mp
import time
from collections import deque


class VisualMovementMonitor:

    def __init__(self):

        self.mp_pose = mp.solutions.pose

        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=False,
            min_detection_confidence=0.55,
            min_tracking_confidence=0.55
        )

        self.drawing = mp.solutions.drawing_utils

        self.wrist_history = {
            "left": deque(maxlen=35),
            "right": deque(maxlen=35)
        }

        self.chest_start_time = None

        self.candidate_start_time = None
        self.last_candidate_time = 0
        self.alert_latched = False

        # Faster confirmation
        self.shaking_confirmation_time = 0.35
        self.chest_confirmation_time = 0.8

    # =====================================
    # HAND SHAKING DETECTION
    # =====================================

    def detect_hand_shaking(self, side, x, y, current_time):

        history = self.wrist_history[side]

        history.append((current_time, x, y))

        while history and current_time - history[0][0] > 0.9:
            history.popleft()

        if len(history) < 8:
            return False

        points = list(history)

        if points[-1][0] - points[0][0] < 0.3:
            return False

        x_values = [p[1] for p in points]
        y_values = [p[2] for p in points]

        x_range = max(x_values) - min(x_values)
        y_range = max(y_values) - min(y_values)

        values = x_values if x_range >= y_range else y_values

        movement_range = max(values) - min(values)

        direction_changes = 0
        previous_direction = 0
        total_movement = 0

        for i in range(1, len(points)):

            dx = points[i][1] - points[i - 1][1]
            dy = points[i][2] - points[i - 1][2]

            total_movement += (dx * dx + dy * dy) ** 0.5

            difference = values[i] - values[i - 1]

            if abs(difference) < 0.008:
                continue

            direction = 1 if difference > 0 else -1

            if (
                previous_direction != 0
                and direction != previous_direction
            ):
                direction_changes += 1

            previous_direction = direction

        return (
            movement_range >= 0.10
            and direction_changes >= 4
            and total_movement >= 0.35
        )

    # =====================================
    # HANDS ON CHEST DETECTION
    # =====================================

    def detect_hands_on_chest(self, landmarks, current_time):

        pose = self.mp_pose.PoseLandmark

        left_shoulder = landmarks[pose.LEFT_SHOULDER.value]
        right_shoulder = landmarks[pose.RIGHT_SHOULDER.value]

        left_hip = landmarks[pose.LEFT_HIP.value]
        right_hip = landmarks[pose.RIGHT_HIP.value]

        left_wrist = landmarks[pose.LEFT_WRIST.value]
        right_wrist = landmarks[pose.RIGHT_WRIST.value]

        required_points = [
            left_shoulder,
            right_shoulder,
            left_hip,
            right_hip,
            left_wrist,
            right_wrist
        ]

        if any(p.visibility < 0.55 for p in required_points):

            self.chest_start_time = None
            return False

        shoulder_x = (
            left_shoulder.x + right_shoulder.x
        ) / 2

        shoulder_y = (
            left_shoulder.y + right_shoulder.y
        ) / 2

        hip_y = (
            left_hip.y + right_hip.y
        ) / 2

        torso_height = hip_y - shoulder_y

        shoulder_width = abs(
            left_shoulder.x - right_shoulder.x
        )

        if torso_height <= 0 or shoulder_width <= 0:

            self.chest_start_time = None
            return False

        chest_left = shoulder_x - shoulder_width * 0.70
        chest_right = shoulder_x + shoulder_width * 0.70

        chest_top = shoulder_y + torso_height * 0.08
        chest_bottom = shoulder_y + torso_height * 0.55

        def hand_inside_chest(wrist):

            return (
                chest_left <= wrist.x <= chest_right
                and chest_top <= wrist.y <= chest_bottom
            )

        both_hands_on_chest = (
            hand_inside_chest(left_wrist)
            and hand_inside_chest(right_wrist)
        )

        if both_hands_on_chest:

            if self.chest_start_time is None:
                self.chest_start_time = current_time

            return (
                current_time - self.chest_start_time
                >= self.chest_confirmation_time
            )

        self.chest_start_time = None
        return False

    # =====================================
    # MAIN CAMERA PROCESSING
    # =====================================

    def process_frame(self, frame):

        current_time = time.monotonic()

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = self.pose.process(rgb_frame)

        candidate = False

        if results.pose_landmarks:

            self.drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS
            )

            landmarks = results.pose_landmarks.landmark

            pose = self.mp_pose.PoseLandmark

            left_wrist = landmarks[pose.LEFT_WRIST.value]
            right_wrist = landmarks[pose.RIGHT_WRIST.value]

            shaking = False

            if left_wrist.visibility >= 0.55:

                shaking = self.detect_hand_shaking(
                    "left",
                    left_wrist.x,
                    left_wrist.y,
                    current_time
                )

            if right_wrist.visibility >= 0.55:

                right_shaking = self.detect_hand_shaking(
                    "right",
                    right_wrist.x,
                    right_wrist.y,
                    current_time
                )

                shaking = shaking or right_shaking

            chest = self.detect_hands_on_chest(
                landmarks,
                current_time
            )

            candidate = shaking or chest

        else:

            self.wrist_history["left"].clear()
            self.wrist_history["right"].clear()
            self.chest_start_time = None

        # =================================
        # ALERT CONTROL
        # =================================

        if candidate:

            if self.candidate_start_time is None:
                self.candidate_start_time = current_time

            self.last_candidate_time = current_time

        else:

            self.candidate_start_time = None

        confirmed = (
            candidate
            and self.candidate_start_time is not None
            and current_time - self.candidate_start_time
            >= self.shaking_confirmation_time
        )

        if confirmed and not self.alert_latched:

            self.alert_latched = True

            print("\n" + "=" * 45, flush=True)
            print("       EMERGENCY WARNING", flush=True)
            print("Suspicious patient movement detected!", flush=True)
            print("Please check the patient immediately.", flush=True)
            print("=" * 45 + "\n", flush=True)

        if (
            self.alert_latched
            and current_time - self.last_candidate_time > 1.5
        ):

            self.alert_latched = False

        alert = self.alert_latched

        # =================================
        # CAMERA WARNING DISPLAY
        # =================================

        if alert:

            cv2.rectangle(
                frame,
                (10, 10),
                (frame.shape[1] - 10, 70),
                (0, 0, 200),
                -1
            )

            cv2.putText(
                frame,
                "EMERGENCY WARNING - CHECK PATIENT",
                (20, 48),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

            return frame, "EMERGENCY WARNING"

        return frame, None

    # =====================================
    # CLOSE CAMERA MODEL
    # =====================================

    def close(self):
        self.pose.close()
