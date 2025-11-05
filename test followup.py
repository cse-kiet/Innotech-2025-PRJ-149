from database import get_db
from followup.followup import schedule_followup, process_pending_followups

# --- Step 1: Create dummy patients ---
dummy_patients = [
    {"name": "Alice", "mobile": "9999000001", "age": 30, "gender": "F", "clinic_id": "clinic_1"},
    {"name": "Bob", "mobile": "9999000002", "age": 40, "gender": "M", "clinic_id": "clinic_2"},
    {"name": "Charlie", "mobile": "9999000003", "age": 35, "gender": "M", "clinic_id": "clinic_3"},
]

patient_ids = []

with get_db() as conn:
    cursor = conn.cursor()
    for p in dummy_patients:
        cursor.execute(
            "INSERT INTO patients (name, mobile, age, gender, clinic_id) VALUES (?, ?, ?, ?, ?)",
            (p["name"], p["mobile"], p["age"], p["gender"], p["clinic_id"])
        )
        pid = cursor.lastrowid
        patient_ids.append(pid)
        print(f"Created patient: {p['name']} with ID {pid}")

# --- Step 2: Schedule follow-ups for all patients (for today) ---
for pid in patient_ids:
    followup_id = schedule_followup(patient_id=pid, days=0)  # days=0 means today
    print(f"Follow-up created: {followup_id} for patient ID {pid}")

# --- Step 3: Process pending follow-ups ---
print("\nProcessing pending follow-ups...\n")
process_pending_followups()
with get_db() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM followups")
    print("All follow-ups in DB:")
    for row in cursor.fetchall():
        print(dict(row))
