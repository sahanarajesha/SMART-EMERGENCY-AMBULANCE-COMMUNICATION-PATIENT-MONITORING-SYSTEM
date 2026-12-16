import cv2
from modules.emergency_action_monitor import EmergencyActionMonitor

monitor = EmergencyActionMonitor()
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not detected.")
else:
    print("Emergency action monitor started.")
    print("Press Q to stop.")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Unable to read camera.")
                break

            frame, warnings = monitor.process_frame(frame)

            for warning in warnings:
                print("WARNING:", warning)

                cv2.putText(
                    frame,
                    warning,
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 0, 255),
                    2
                )

            cv2.imshow("Smart Ambulance - Emergency Actions", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        monitor.close()
        cv2.destroyAllWindows()