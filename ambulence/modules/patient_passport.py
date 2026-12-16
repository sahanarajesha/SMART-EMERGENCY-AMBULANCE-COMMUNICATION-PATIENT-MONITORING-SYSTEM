import uuid
from datetime import datetime
from database import connect


def register_patient(
    patient_name,
    age,
    gender,
    phone,
    known_conditions,
    allergies,
    medications,
    symptoms,
    ambulance_id,
    destination_hospital
):
    emergency_id = "EMS-" + uuid.uuid4().hex[:8].upper()

    with connect() as db:
        db.execute("""
            INSERT INTO patients (
                emergency_id,
                patient_name,
                age,
                gender,
                phone,
                known_conditions,
                allergies,
                medications,
                symptoms,
                ambulance_id,
                destination_hospital,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            emergency_id,
            patient_name,
            age,
            gender,
            phone,
            known_conditions,
            allergies,
            medications,
            symptoms,
            ambulance_id,
            destination_hospital,
            datetime.now().isoformat(timespec="seconds")
        ))

    return emergency_id


def get_patient(emergency_id):
    with connect() as db:
        patient = db.execute(
            "SELECT * FROM patients WHERE emergency_id = ?",
            (emergency_id,)
        ).fetchone()

    return patient

def get_all_patients():
    with connect() as db:
        patients = db.execute("""
            SELECT *
            FROM patients
            ORDER BY created_at DESC
        """).fetchall()

    return patients
