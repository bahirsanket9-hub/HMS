import json
from datetime import date, timedelta, time

import requests


BASE_URL = "http://localhost:8000"


def pretty(label, resp):
    try:
        body = resp.json()
    except Exception:
        body = resp.text
    print(f"\n=== {label} ===")
    print("Status:", resp.status_code)
    print("Body:", json.dumps(body, indent=2, default=str) if isinstance(body, dict) else body)


def main():
    # Sessions for doctor and patient (session cookies)
    doctor_sess = requests.Session()
    patient_sess = requests.Session()

    # 1) Sign up doctor
    doctor_payload = {
        "username": "dr_demo",
        "email": "dr_demo@example.com",
        "password": "Pass1234",
        "confirm_password": "Pass1234",
        "role": "doctor",
    }
    resp = requests.post(f"{BASE_URL}/users/signup/", json=doctor_payload)
    pretty("Doctor signup", resp)

    # 2) Sign up patient
    patient_payload = {
        "username": "patient_demo",
        "email": "patient_demo@example.com",
        "password": "Pass1234",
        "confirm_password": "Pass1234",
        "role": "patient",
    }
    resp = requests.post(f"{BASE_URL}/users/signup/", json=patient_payload)
    pretty("Patient signup", resp)

    # 3) Login doctor
    resp = doctor_sess.post(
        f"{BASE_URL}/users/login/",
        json={"username": "dr_demo", "password": "Pass1234"},
    )
    pretty("Doctor login", resp)

    # 4) Doctor creates two slots for tomorrow
    tomorrow = date.today() + timedelta(days=1)
    slot_payloads = [
        {
            "date": tomorrow.isoformat(),
            "start_time": time(10, 0).strftime("%H:%M"),
            "end_time": time(10, 30).strftime("%H:%M"),
        },
        {
            "date": tomorrow.isoformat(),
            "start_time": time(11, 0).strftime("%H:%M"),
            "end_time": time(11, 30).strftime("%H:%M"),
        },
    ]
    for i, payload in enumerate(slot_payloads, start=1):
        resp = doctor_sess.post(f"{BASE_URL}/doctors/create_slot/", json=payload)
        pretty(f"Doctor create slot {i}", resp)

    # 5) Patient login
    resp = patient_sess.post(
        f"{BASE_URL}/users/login/",
        json={"username": "patient_demo", "password": "Pass1234"},
    )
    pretty("Patient login", resp)

    # 6) Patient views available slots
    resp = patient_sess.get(f"{BASE_URL}/doctors/slots/")
    pretty("Patient view available slots", resp)
    slots = resp.json() if resp.ok else []

    if not slots:
        print("No available slots to book, stopping.")
        return

    slot_id = slots[0]["slot_id"]

    # 7) Patient books first slot
    resp = patient_sess.post(f"{BASE_URL}/booking/book/{slot_id}/")
    pretty("Patient book slot", resp)

    # 8) Try booking same slot again to confirm it's blocked
    resp = patient_sess.post(f"{BASE_URL}/booking/book/{slot_id}/")
    pretty("Patient book same slot again (should fail)", resp)

    # 9) Doctor dashboard
    resp = doctor_sess.get(f"{BASE_URL}/doctors/dashboard/")
    pretty("Doctor dashboard", resp)

    # 10) Patient dashboard
    resp = patient_sess.get(f"{BASE_URL}/booking/dashboard/")
    pretty("Patient dashboard", resp)


if __name__ == "__main__":
    main()

