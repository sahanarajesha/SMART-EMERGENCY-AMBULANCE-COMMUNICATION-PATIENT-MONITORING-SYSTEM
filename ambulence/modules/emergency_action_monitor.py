import cv2
import mediapipe as mp
import time


class EmergencyActionMonitor:

    def __init__(self):
        self.mp_pose = mp.solutions.pose

        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.arm_raise_start = None
        self.lean_start = None
        self.last_alerts = {}

    def process_frame(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)

        warnings = []
        current_time = time.time()

        if not results.pose_landmarks:
            return frame, warnings

        lm = results.pose_landmarks.landmark
        P = self.mp_pose.PoseLandmark

        left_shoulder = lm[P.LEFT_SHOULDER]
        right_shoulder = lm[P.RIGHT_SHOULDER]
        left_elbow = lm[P.LEFT_ELBOW]
        right_elbow = lm[P.RIGHT_ELBOW]
        left_wrist = lm[P.LEFT_WRIST]
        right_wrist = lm[P.RIGHT_WRIST]
        left_hip = lm[P.LEFT_HIP]
        right_hip = lm[P.RIGHT_HIP]

        required = [
            left_shoulder, right_shoulder,
            left_wrist, right_wrist,
            left_hip, right_hip
        ]

        visible = all(point.visibility > 0.6 for point in required)

        if visible:

            # 1. Possible chest-clutching gesture
            chest_x = (
                left_shoulder.x + right_shoulder.x
            ) / 2

            chest_y = (
                left_shoulder.y + right_shoulder.y
            ) / 2

            left_hand_near_chest = (
                abs(left_wrist.x - chest_x) < 0.18
                and 0.02 < left_wrist.y - chest_y < 0.35
            )

            right_hand_near_chest = (
                abs(right_wrist.x - chest_x) < 0.18
                and 0.02 < right_wrist.y - chest_y < 0.35
            )

            if left_hand_near_chest or right_hand_near_chest:
                warnings.append(
                    "Chest-clutching gesture observed - check patient"
                )

            # 2. Possible arm drift demonstration
            arms_raised = (
                left_wrist.y < left_shoulder.y - 0.05
                and right_wrist.y < right_shoulder.y - 0.05
            )

            if arms_raised:

                if self.arm_raise_start is None:
                    self.arm_raise_start = {
                        "time": current_time,
                        "left_y": left_wrist.y,
                        "right_y": right_wrist.y
                    }

                else:
                    elapsed = (
                        current_time - self.arm_raise_start["time"]
                    )

                    left_drop = (
                        left_wrist.y - self.arm_raise_start["left_y"]
                    )

                    right_drop = (
                        right_wrist.y - self.arm_raise_start["right_y"]
                    )

                    if elapsed >= 2 and (
                        left_drop > 0.08 or right_drop > 0.08
                    ):
                        warnings.append(
                            "Uneven arm movement observed - possible stroke warning sign"
                        )

            else:
                self.arm_raise_start = None

            # 3. Forward-leaning posture observation
            # Most useful when the patient is viewed from the side.
            shoulder_x = (
                left_shoulder.x + right_shoulder.x
            ) / 2

            hip_x = (
                left_hip.x + right_hip.x
            ) / 2

            forward_lean = abs(shoulder_x - hip_x) > 0.12

            if forward_lean:

                if self.lean_start is None:
                    self.lean_start = current_time

                elif current_time - self.lean_start >= 3:
                    warnings.append(
                        "Forward-leaning posture observed - check breathing"
                    )

            else:
                self.lean_start = None

        mp.solutions.drawing_utils.draw_landmarks(
            frame,
            results.pose_landmarks,
            self.mp_pose.POSE_CONNECTIONS
        )

        # Avoid repeating the same warning continuously.
        filtered_warnings = []

        for warning in warnings:
            last_time = self.last_alerts.get(warning, 0)

            if current_time - last_time >= 5:
                filtered_warnings.append(warning)
                self.last_alerts[warning] = current_time

        return frame, filtered_warnings

    def close(self):
        self.pose.close()