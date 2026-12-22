import jwt
import datetime
import random
import os
from dotenv import load_dotenv
from db import insert_prescription

load_dotenv()
SECRET_KEY = os.getenv("JWT_SECRET_KEY")

PATIENT_ID = 1
DOCTOR_ID = 1
MEDICINE_ID = 1

def generate_data():
    print("Generating real prescription data...")

    # 1. Create data payload (Digital Certs)
    payload = {
        "patient_id": PATIENT_ID,
        "medicine_id": MEDICINE_ID,
        "nonce": random.randint(100000, 999999)
    }

    # 2. Sign the payload to create a JWT
    if not SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY must be set in the environment or .env file.")
    qr_token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    # 3. Insert prescription into the database
    try:
        pid = insert_prescription(
            patient_id=PATIENT_ID,
            doctor_id=DOCTOR_ID,
            medicine_id=MEDICINE_ID,
            quantity=30,
            direction="Take 1 tablet twice DAILY after meals",
            indication="Hypertension Control",
            supply_days=30,
            refills=3,
            qr_string=qr_token
        )
        print(f"Successfully inserted prescription with ID: {pid}")
        print(f"    ID: {pid}")
        print("--------------------------------")
        print("SCAN THIS PRESCRIPTION QR CODE:")
        print(qr_token)
        print("--------------------------------")
        print("1. Copy the string above.")
        print("2. Open a QR code generator (e.g., https://www.qr-code-generator.com/).")
        print("3. Paste the string to generate the QR code.")

    except Exception as e:
        print(f"Error inserting prescription: {e}")

if __name__ == "__main__":
    generate_data()
