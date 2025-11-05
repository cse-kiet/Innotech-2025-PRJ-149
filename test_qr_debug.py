# test_qr_debug.py
from database import get_db

def test_insert_patient():
    patient_data = {
        "name": "Debug Patient",
        "mobile": "9999999999",
        "age": 25,
        "gender": "M",
        "clinic_id": "CLINIC001"
    }

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO patients (name, mobile, age, gender, clinic_id)
            VALUES (?, ?, ?, ?, ?)
        """, (patient_data["name"], patient_data["mobile"], patient_data["age"],
              patient_data["gender"], patient_data["clinic_id"]))
        
        # Commit happens automatically in get_db()
        print(f"Inserted patient with ID: {cursor.lastrowid}")

    # Verify insert immediately
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE mobile=?", (patient_data["mobile"],))
        row = cursor.fetchone()
        if row:
            print("Patient exists in DB:", dict(row))
        else:
            print("Insert failed!")

if __name__ == "__main__":
    test_insert_patient()

