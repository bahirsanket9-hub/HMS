"""
Simple test to check booking and see actual error messages.
"""
import requests
import json

BASE_URL = "http://localhost:8000"

# Create sessions to maintain cookies
doctor_sess = requests.Session()
patient_sess = requests.Session()

print("=== Testing Booking with Calendar Integration ===\n")

# 1) Doctor login
print("1. Doctor login...")
resp = doctor_sess.post(
    f"{BASE_URL}/users/login/",
    json={"username": "dr_demo", "password": "Pass1234"}
)
print(f"   Status: {resp.status_code}")
if resp.status_code != 200:
    print(f"   Error: {resp.text}")
    exit(1)

# 2) Patient login
print("2. Patient login...")
resp = patient_sess.post(
    f"{BASE_URL}/users/login/",
    json={"username": "patient_demo", "password": "Pass1234"}
)
print(f"   Status: {resp.status_code}")
if resp.status_code != 200:
    print(f"   Error: {resp.text}")
    exit(1)

# 3) Get available slots
print("3. Getting available slots...")
resp = patient_sess.get(f"{BASE_URL}/doctors/slots/")
print(f"   Status: {resp.status_code}")
if resp.status_code != 200:
    print(f"   Error: {resp.text}")
    exit(1)

slots = resp.json()
if not slots:
    print("   No available slots found!")
    exit(1)

print(f"   Found {len(slots)} available slots")
# Use the most recent slot (last in list) to avoid conflicts
slot_id = slots[-1]["slot_id"]
slot_info = slots[-1]
print(f"   Booking slot ID: {slot_id}")
print(f"   Slot details: Doctor={slot_info['doctor']}, Date={slot_info['date']}, Time={slot_info['start_time']}-{slot_info['end_time']}")

# 4) Book the slot
print("\n4. Booking slot (this will trigger Google Calendar integration)...")
print("   NOTE: If this is the first time, browser windows may open for OAuth consent.")
print("   Please complete the OAuth flow for both doctor and patient accounts.\n")

resp = patient_sess.post(f"{BASE_URL}/booking/book/{slot_id}/")
print(f"   Status: {resp.status_code}")

try:
    body = resp.json()
    print(f"   Response: {json.dumps(body, indent=2)}")
except:
    print(f"   Response (text): {resp.text[:500]}")

if resp.status_code == 200:
    print("\n[SUCCESS] Booking completed! Check both Google Calendars for events.")
else:
    print("\n[ERROR] Booking failed. Check the error message above.")
