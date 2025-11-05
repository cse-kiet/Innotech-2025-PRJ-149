# generate_qr.py
import json
import qrcode
import os

CONFIG_PATH = "config/clinics.json"
OUTPUT_DIR = "frontend/qrcodes"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load clinics
with open(CONFIG_PATH, "r") as f:
    data = json.load(f)

for clinic in data["clinics"]:
    clinic_id = clinic["clinic_id"]
    qr_filename = f"{OUTPUT_DIR}/{clinic_id}.png"

    # Generate QR code (clinic_id encoded)
    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )
    qr.add_data(clinic_id)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(qr_filename)

    # Add QR path to clinic dict
    clinic["qr_path"] = qr_filename

# Save updated clinics.json
with open(CONFIG_PATH, "w") as f:
    json.dump(data, f, indent=4)

print(f"QR codes generated for {len(data['clinics'])} clinics.")
