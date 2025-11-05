# intake/upload.py
# import os
# import shutil
# from database import get_db

# UPLOAD_DIR = "reports"  # base folder to save all reports


# def save_report(patient_id, clinic_id, file_path):
#     """
#     Saves a patient report to the correct clinic folder and stores path in the DB.
#     """
#     # Ensure clinic folder exists
#     clinic_folder = os.path.join(UPLOAD_DIR, clinic_id)
#     os.makedirs(clinic_folder, exist_ok=True)

#     # Copy file to clinic folder
#     filename = os.path.basename(file_path)
#     dest_path = os.path.join(clinic_folder, filename)
#     shutil.copy(file_path, dest_path)  # simple file copy

#     # Store in DB
#     with get_db() as conn:
#         cursor = conn.cursor()
#         cursor.execute(
#             "INSERT INTO reports (patient_id, file_path) VALUES (?, ?)",
#             (patient_id, dest_path)
#         )

#     return dest_path

# intake/upload.py
import os
import shutil
from database import get_db

UPLOAD_DIR = "reports"

def save_report(patient_id, clinic_id, file_path):
    clinic_folder = os.path.join(UPLOAD_DIR, clinic_id)
    os.makedirs(clinic_folder, exist_ok=True)

    filename = os.path.basename(file_path)
    dest_path = os.path.join(clinic_folder, filename)
    shutil.move(file_path, dest_path)  # move from temp to clinic folder

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reports (patient_id, file_path) VALUES (?, ?)",
            (patient_id, dest_path)
        )
        conn.commit()

    return dest_path
