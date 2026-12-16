
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response,
    jsonify
)
import uuid
from datetime import datetime
from database import connect

import cv2
import threading
import webbrowser

from threading import Timer

from modules.visual_monitor import VisualMovementMonitor
from modules.patient_passport import (
    register_patient,
    get_patient,
    get_all_patients
)
from modules.condition_guidance import CONDITION_GUIDANCE, get_guidance
from modules.dataset_guidance import get_condition_guidance


app = Flask(__name__)


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("home.html")


# ==========================================
# PATIENT REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def registration():

    if request.method == "POST":
        try:
            name = request.form.get("patient_name", "").strip()
            age = int(request.form.get("age", ""))
            phone = request.form.get("phone", "").strip()

            if not name or age < 0 or age > 120:
                return "Please enter a valid patient name and age.", 400

            emergency_id = register_patient(
                name,
                age,
                request.form.get("gender", ""),
                phone,
                request.form.get("known_conditions", ""),
                request.form.get("allergies", ""),
                request.form.get("medications", ""),
                request.form.get("symptoms", ""),
                request.form.get("ambulance_id", ""),
                request.form.get("destination_hospital", "")
            )

            return render_template(
              "registration.html",
               emergency_id=emergency_id,
               hospital_notification_url=url_for(
               "hospital_notification",
               emergency_id=emergency_id
            )
            )

        except ValueError:
            return "Please enter a valid age.", 400

    return render_template("registration.html")


# ==========================================
# PATIENT DIGITAL PASSPORT
# ==========================================

@app.route("/patient/<emergency_id>")
def patient_details(emergency_id):

    patient = get_patient(emergency_id)

    if patient is None:
        return "Patient record not found.", 404

    return render_template(
        "passport.html",
        patient=patient
    )

@app.route("/patient-history")
def patient_history():

    patients = get_all_patients()

    return render_template(
        "patient_history.html",
        patients=patients,
        total_patients=len(patients)
    )



# ==========================================
# EMERGENCY CONDITION GUIDANCE
# ==========================================

@app.route("/patient/<emergency_id>/guidance", methods=["GET", "POST"])
def patient_guidance(emergency_id):

    patient = get_patient(emergency_id)

    if not patient:
        return "Patient record not found", 404

    selected_conditions = []
    guidance_results = []

    if request.method == "POST":

        selected_conditions = request.form.getlist("conditions")

        for condition in selected_conditions:

            dataset_result = get_condition_guidance(condition)

            if dataset_result:

                guidance = dataset_result["guidance"]
                matched_question = dataset_result["question"]
                score = dataset_result["score"]
                source = "Downloaded First-Aid Dataset"

            else:

                guidance = get_guidance(condition)
                matched_question = None
                score = None
                source = "Existing Guidance"

            guidance_results.append({
                "condition": condition,
                "guidance": guidance,
                "matched_question": matched_question,
                "score": score,
                "source": source
            })

    return render_template(
        "condition_guidance.html",
        patient=patient,
        conditions=list(CONDITION_GUIDANCE.keys()),
        selected_conditions=selected_conditions,
        guidance_results=guidance_results
    )

# ==========================================
# PATIENT MONITORING DASHBOARD
# ==========================================

camera_lock = threading.Lock()

monitor_status = {
    "active": False,
    "alert": False,
    "message": "No suspicious movement detected. Monitoring is ready."
}


@app.route("/patient-monitoring")
def patient_monitoring():

    return render_template("monitoring.html")


# ==========================================
# LIVE CAMERA FRAME GENERATOR
# ==========================================

def generate_monitor_frames():

    with camera_lock:

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():

            monitor_status["active"] = False
            monitor_status["alert"] = False
            monitor_status["message"] = "Camera could not be opened."

            camera.release()
            return

        monitor = VisualMovementMonitor()

        monitor_status["active"] = True
        monitor_status["alert"] = False
        monitor_status["message"] = (
            "No suspicious movement detected. Monitoring is active."
        )

        try:

            while True:

                success, frame = camera.read()

                if not success:

                    monitor_status["active"] = False
                    monitor_status["alert"] = False
                    monitor_status["message"] = "Camera connection lost."
                    break

                frame, alert = monitor.process_frame(frame)

                if alert:

                    monitor_status["alert"] = True

                    monitor_status["message"] = (
                        "EMERGENCY WARNING: Suspicious patient movement detected! "
                        "Please check the patient immediately."
                    )

                else:

                    monitor_status["alert"] = False

                    monitor_status["message"] = (
                        "No suspicious movement detected. "
                        "Patient monitoring is active."
                    )

                encoded, buffer = cv2.imencode(".jpg", frame)

                if not encoded:
                    continue

                frame_bytes = buffer.tobytes()

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + frame_bytes
                    + b"\r\n"
                )

        finally:

            camera.release()
            monitor.close()

            monitor_status["active"] = False
            monitor_status["alert"] = False
            monitor_status["message"] = (
                "Patient monitoring stopped."
            )


# ==========================================
# LIVE CAMERA ROUTE
# ==========================================

@app.route("/video_feed")
def video_feed():

    return Response(
        generate_monitor_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ==========================================
# MONITORING STATUS ROUTE
# ==========================================

@app.route("/monitor_status")
def get_monitor_status():

    return jsonify(monitor_status)

# ==========================================
# HOSPITAL EMERGENCY NOTIFICATION
# ==========================================

@app.route("/hospital-notification/<emergency_id>", methods=["GET", "POST"])
def hospital_notification(emergency_id):

    patient = get_patient(emergency_id)

    if patient is None:
        return "Patient record not found", 404

    eta_minutes = 8

    if request.method == "POST":
        try:
            eta_minutes = int(request.form.get("eta_minutes", 8))

            if eta_minutes < 1 or eta_minutes > 180:
                return "Enter an ETA between 1 and 180 minutes.", 400

        except ValueError:
            return "Invalid arrival time.", 400

    message = (
        "EMERGENCY AMBULANCE ALERT\n"
        f"Patient: {patient['patient_name']}\n"
        f"Emergency ID: {patient['emergency_id']}\n"
        f"Ambulance: {patient['ambulance_id']}\n"
        f"Symptoms: {patient['symptoms']}\n"
        f"Destination: {patient['destination_hospital']}\n"
        f"Estimated arrival: {eta_minutes} minutes.\n"
        "Please prepare the emergency receiving team."
    )

    with connect() as db:
        db.execute("""
            INSERT OR REPLACE INTO communication_messages (
                message_id,
                patient_id,
                destination,
                message_type,
                message_content,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "HOSP-" + emergency_id,
            patient["id"],
            patient["destination_hospital"],
            "Hospital Emergency Alert",
            message,
            "Prepared - Not Sent",
            datetime.now().isoformat(timespec="seconds")
        ))

    return render_template(
        "hospital_notification.html",
        patient=patient,
        eta_minutes=eta_minutes
    )


# ==========================================
# PATIENT ARRIVAL CONFIRMATION
# ==========================================

@app.route("/patient-arrival/<emergency_id>", methods=["GET", "POST"])
def patient_arrival(emergency_id):

    patient = get_patient(emergency_id)

    if patient is None:
        return "Patient record not found", 404

    if request.method == "POST":

        message = (
            "PATIENT ARRIVAL UPDATE\n"
            f"Emergency ID: {patient['emergency_id']}\n"
            f"Patient: {patient['patient_name']}\n"
            f"Ambulance: {patient['ambulance_id']}\n"
            f"Hospital: {patient['destination_hospital']}\n"
            "Status: Patient arrived at hospital."
        )

        with connect() as db:
            db.execute("""
                INSERT INTO communication_messages (
                    message_id,
                    patient_id,
                    destination,
                    message_type,
                    message_content,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                "ARR-" + emergency_id + "-" + uuid.uuid4().hex[:8],
                patient["id"],
                patient["destination_hospital"],
                "Patient Arrival Update",
                message,
                "Prepared - Not Sent",
                datetime.now().isoformat(timespec="seconds")
            ))

        return render_template(
            "ambulance_arrival.html",
            patient=patient
        )

    return render_template(
        "ambulance_arrival.html",
        patient=patient
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    url = "http://127.0.0.1:5000"

    Timer(
        1.5,
        lambda: webbrowser.open(url)
    ).start()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )

