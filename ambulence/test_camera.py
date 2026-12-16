
import cv2
from modules.visual_monitor import VisualMovementMonitor


def main():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Camera could not be opened.")
        return

    monitor = VisualMovementMonitor()

    print("Camera monitoring started.")
    print("Try shaking your hands or holding your hands over your chest.")
    print("Press Q to stop.")

    try:
        while True:

            success, frame = camera.read()

            if not success:
                print("Could not read camera frame.")
                break

            frame, alert = monitor.process_frame(frame)

            cv2.imshow("Patient Movement Monitoring", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        monitor.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
