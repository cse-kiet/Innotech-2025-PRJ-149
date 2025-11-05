# intake/qr_forms.py
import json
from database import get_db

# Load clinic info once at startup
with open("config/clinics.json") as f:
    CLINICS = {c["clinic_id"]: c for c in json.load(f)["clinics"]}


def get_clinic_from_qr(qr_code_path):
    """
    Input: QR code path scanned by patient
    Output: clinic_id if found, else None
    """
    for clinic_id, data in CLINICS.items():
        if data["qr_code"] == qr_code_path:
            return clinic_id
    return None


def submit_patient_form(qr_code_path, name, mobile, age, gender, symptoms):
    """
    Handles patient intake form submission
    """
    clinic_id = get_clinic_from_qr(qr_code_path)
    if not clinic_id:
        raise ValueError("Clinic QR code not recognized")

    # Save to database
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (name, mobile, age, gender, clinic_id) VALUES (?, ?, ?, ?, ?)",
            (name, mobile, age, gender, clinic_id)
        )
        patient_id = cursor.lastrowid

        # Optionally, store symptoms in summaries table for now
        summary_text = f"Symptoms: {symptoms}"
        cursor.execute(
            "INSERT INTO summaries (patient_id, summary_text) VALUES (?, ?)",
            (patient_id, summary_text)
        )

    return patient_id, clinic_id
