# ==============================================
# Dental Clinic Management System (Console)
# NOTE: Educational version aligned with Week 1–3 topics.
# Persistence: JSON files under ./Dental_Clinic next to this script.
# Do not introduce external libraries; standard library only.
# ==============================================

import os
import json
import uuid
from datetime import datetime, timedelta

# ---------- small utils ----------
def sanitize_name(s: str) -> str:
    if not isinstance(s, str):
        return ""
    s = s.strip()
    s = s.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_")
    s = s.replace("?", "_").replace('"', "_").replace("<", "_").replace(">", "_").replace("|", "_")
    return "_".join(s.split())

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def safe_write_json(path: str, data):
    ensure_dir(os.path.dirname(path))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    os.replace(tmp, path)

def load_json(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def normalized_phone_str(phone: str) -> str:
    if not phone:
        return ""
    return phone.replace(" ", "").replace("-", "").replace("+", "")

def short_uuid() -> str:
    return uuid.uuid4().hex[:8]

def parse_hhmm(s: str):
    try:
        return datetime.strptime(s, "%H:%M").time()
    except Exception:
        return None

# ---------- paths ----------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(SCRIPT_DIR, "Dental_Clinic")
DOCTORS_DIR = os.path.join(BASE_DIR, "Doctors")
# Optional loose patients directory (if ever used)
PATIENTS_DIR = os.path.join(BASE_DIR, "Patients")
SHIFTS_FILE = os.path.join(BASE_DIR, "doctors_shifts.json")
APPOINTMENTS_FILE = os.path.join(BASE_DIR, "appointments.json")

def doctor_folder(name: str) -> str:
    return os.path.join(DOCTORS_DIR, sanitize_name(name))

def doctor_info_path_by_name(name: str) -> str:
    return os.path.join(doctor_folder(name), "doctor_info.json")

def patient_file_path(doctor_name: str, patient_id: str, patient_name: str, diagnosis: str) -> str:
    diagnosis_folder = os.path.join(doctor_folder(doctor_name), sanitize_name(diagnosis))
    ensure_dir(diagnosis_folder)
    filename = f"{patient_id}_{sanitize_name(patient_name)}.json"
    return os.path.join(diagnosis_folder, filename)

# ---------- input & validation ----------
def validate_phone_interactive(label: str) -> str:
    while True:
        phone = input(f"Enter {label} phone number: ").strip()
        if phone == "":
            print("Phone number cannot be empty.")
            continue
        digits_only = normalized_phone_str(phone)
        if not digits_only.isdigit():
            print("Please enter only numbers and optional + or spaces/dashes.")
            continue
        if len(digits_only) < 10 or len(digits_only) > 13:
            print("Phone number must be between 10 and 13 digits (excluding +).")
            continue

        if phone.startswith("0"):
            if len(digits_only) == 11:
                return phone
            else:
                print("Local numbers starting with 0 should be 11 digits (like 05XXXXXXXXX).")
                continue
        elif phone.startswith("+") or phone.startswith("00"):
            if digits_only in {"90", "0090"}:
                print("Incomplete international number. Please include full number after country code.")
                continue
            if 12 <= len(digits_only) <= 13:
                return phone
            else:
                print("Invalid international number length (should be 12–13 digits).")
                continue
        else:
            if 10 <= len(digits_only) <= 13:
                return phone
            print("Include country code (e.g., +90) or start with 0 for local format.")
            continue

def collect_full_identity(role_label: str = "person") -> dict:
    print(f"\n--- Enter {role_label} identity ---")
    first_name = ""
    while not first_name:
        first_name = input("Enter first name: ").strip()
    last_name = ""
    while not last_name:
        last_name = input("Enter last name: ").strip()
    father_name = input("Enter father's name (single name): ").strip() or None
    mother_name = input("Enter mother's name (single name): ").strip() or None
    full_name = f"{first_name} {last_name}".strip()
    return {
        "first_name": first_name,
        "last_name": last_name,
        "full_name": full_name,
        "father_name": father_name,
        "mother_name": mother_name,
    }

# ---------- doctor helpers ----------
def get_doctor_list(print_list: bool = True):
    doctors = []
    if os.path.exists(DOCTORS_DIR):
        for folder in os.listdir(DOCTORS_DIR):
            info_path = os.path.join(DOCTORS_DIR, folder, "doctor_info.json")
            data = load_json(info_path)
            if data:
                data.setdefault("first_name", data.get("first_name") or "")
                data.setdefault("last_name", data.get("last_name") or "")
                if not data.get("full_name"):
                    data["full_name"] = (data["first_name"] + " " + data["last_name"]).strip()
                data.setdefault("doctor_id", data.get("doctor_id") or short_uuid())
                doctors.append(data)
    if print_list:
        if not doctors:
            print("No doctors registered yet.")
        else:
            print("\n=== All Doctors ===")
            for i, d in enumerate(doctors, start=1):
                print(f"{i}. {d.get('full_name','<no name>')} | Specialty: {d.get('specialty')} | ID: {d.get('doctor_id')}")
    return doctors

def list_doctors():
    get_doctor_list(print_list=True)

def find_doctor_by_name(name: str):
    target = (name or "").strip().lower()
    for folder in os.listdir(DOCTORS_DIR) if os.path.exists(DOCTORS_DIR) else []:
        info_path = os.path.join(DOCTORS_DIR, folder, "doctor_info.json")
        data = load_json(info_path)
        if data and data.get("full_name", "").lower() == target:
            return data, info_path
    return None, None

# ---------- shifts ----------
def load_shifts():
    return load_json(SHIFTS_FILE) or {}

def save_shifts(shifts):
    ensure_dir(os.path.dirname(SHIFTS_FILE))
    safe_write_json(SHIFTS_FILE, shifts)

def manage_shifts_interactive():
    print("\n=== Manage Shifts ===")
    shifts = load_shifts()
    get_doctor_list(print_list=True)
    print("\nOptions: 1-Add/Update doctor shifts 2-Show shifts 3-Exit")
    choice = input("Choose: ").strip()
    if choice == "1":
        doc_name = input("Enter doctor's full name for shifts: ").strip()
        doc_data, _ = find_doctor_by_name(doc_name)
        if not doc_data:
            print("Doctor not found. Add doctor first.")
            return
        doc_key = sanitize_name(doc_data["full_name"])
        shifts.setdefault(doc_key, {})
        day = input("Enter day name (e.g. Monday): ").strip()
        times = input("Enter time-ranges comma separated (e.g. 09:00-13:00,15:00-19:00): ").strip()
        ranges = [r.strip() for r in times.split(",") if r.strip()]
        shifts[doc_key][day] = ranges
        save_shifts(shifts)
        print("Shifts updated.")
    elif choice == "2":
        if not shifts:
            print("No shifts found.")
            return
        print("\nCurrent shifts:")
        for doc_key, schedule in shifts.items():
            print(f"- {doc_key}:")
            for day, ranges in schedule.items():
                print(f"  {day}: {', '.join(ranges)}")
    else:
        return

def get_available_doctors_at(dt: datetime):
    shifts = load_shifts()
    weekday = dt.strftime("%A")
    available = []
    for folder in os.listdir(DOCTORS_DIR) if os.path.exists(DOCTORS_DIR) else []:
        info_path = os.path.join(DOCTORS_DIR, folder, "doctor_info.json")
        data = load_json(info_path)
        if not data:
            continue
        full_name = data.get("full_name", "").strip()
        if not full_name:
            continue
        doc_key = sanitize_name(full_name)
        schedule = shifts.get(doc_key, {})
        ranges = schedule.get(weekday, [])
        for r in ranges:
            try:
                start_str, end_str = r.split("-")
                start_dt = parse_hhmm(start_str.strip())
                end_dt = parse_hhmm(end_str.strip())
                if not start_dt or not end_dt:
                    continue
                now_t = dt.time()
                if start_dt <= now_t <= end_dt:
                    available.append(data)
                    break
            except Exception:
                continue
    return available

# ---------- patients ----------
BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

def collect_address() -> dict:
    print("\n--- Patient Address Details ---")
    while True:
        country = input("Country: ").strip()
        if country: break
        print("Country cannot be empty.")
    while True:
        city = input("City: ").strip()
        if city: break
        print("City cannot be empty.")
    district = input("District / Neighborhood (optional): ").strip() or None
    while True:
        street = input("Street name: ").strip()
        if street: break
        print("Street cannot be empty.")
    while True:
        building = input("Building name/number: ").strip()
        if building: break
        print("Building cannot be empty.")
    while True:
        apartment = input("Apartment number: ").strip()
        if apartment: break
        print("Apartment number cannot be empty.")
    parts = [apartment, building, street]
    if district: parts.append(district)
    parts.append(city)
    parts.append(country)
    one_line = ", ".join([p for p in parts if p])
    print(f"\nFull address recorded: {one_line}")
    return {
        "country": country,
        "city": city,
        "district": district,
        "street": street,
        "building": building,
        "apartment": apartment,
        "full_address": one_line,
    }

def save_patient_under_doctor(patient: dict, doctor_name: str, diagnosis: str):
    path = patient_file_path(doctor_name, patient["patient_id"], patient.get("full_name",""), diagnosis)
    safe_write_json(path, patient)
    print(f"Patient file saved in: {path} (id: {patient['patient_id']})")

def create_doctor_interactive(prefill_name: str = ""):
    print("\n=== Add Doctor ===")
    identity = collect_full_identity("doctor") if not prefill_name else None
    if prefill_name:
        pre = prefill_name.strip().split()
        first = pre[0] if len(pre) > 0 else ""
        last = " ".join(pre[1:]) if len(pre) > 1 else ""
        identity = {
            "first_name": first,
            "last_name": last,
            "full_name": f"{first} {last}".strip(),
            "father_name": None,
            "mother_name": None,
        }
    specialty = input("Enter specialty: ").strip() or None
    phone = validate_phone_interactive("doctor")
    email = input("Enter email: ").strip() or None
    doctor_id = short_uuid()
    doctor_data = {
        "doctor_id": doctor_id,
        "first_name": identity.get("first_name"),
        "last_name": identity.get("last_name"),
        "full_name": identity.get("full_name"),
        "father_name": identity.get("father_name"),
        "mother_name": identity.get("mother_name"),
        "specialty": specialty,
        "phone": phone,
        "normalized_phone": normalized_phone_str(phone),
        "email": email,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    path = doctor_info_path_by_name(doctor_data["full_name"])
    safe_write_json(path, doctor_data)
    print(f"Doctor saved at: {path} (id: {doctor_id})")

def add_patient_interactive():
    print("\n=== Add Patient ===")
    identity = collect_full_identity("patient")
    while True:
        age = input("Enter age: ").strip()
        if age.isdigit():
            break
        print("Age must be a number.")
    while True:
        gender = input("Enter gender (M/F): ").upper().strip()
        if gender in {"M", "F"}:
            break
        print("Please enter only M or F.")
    print("\nSelect blood type:")
    for i, b in enumerate(BLOOD_TYPES, start=1):
        print(f"{i}. {b}")
    while True:
        choose = input("Choose number for blood type: ").strip()
        if choose.isdigit() and 1 <= int(choose) <= len(BLOOD_TYPES):
            blood_type = BLOOD_TYPES[int(choose) - 1]
            break
        print("Invalid choice.")
    phone = validate_phone_interactive("patient")
    print("\n--- Emergency Contact ---")
    emergency_name = input("Enter emergency contact name: ").strip() or None
    emergency_phone = None
    emergency_relation = None
    if emergency_name:
        emergency_phone = validate_phone_interactive("emergency contact")
        emergency_relation = input("Enter relationship (e.g., Father, Spouse, Friend): ").strip() or None
    address = collect_address()

    print("\nChoose doctor assignment:")
    now_dt = datetime.now()
    available = get_available_doctors_at(now_dt)
    doctor_name = None
    if available:
        print("Doctors currently on shift:")
        for idx, d in enumerate(available, start=1):
            print(f"{idx}. {d.get('full_name','')} | {d.get('specialty')}")
        print(f"{len(available)+1}. Type a doctor's name manually")
        pick = input("Choose option: ").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(available):
            doctor_name = available[int(pick)-1]["full_name"]
    if not doctor_name:
        list_doctors()
        doctor_name = input("Enter responsible doctor name: ").strip()

    doc_data, _ = find_doctor_by_name(doctor_name)
    if not doc_data:
        print("Doctor not found.")
        create_now = input("Create this doctor now? (y/n): ").strip().lower()
        if create_now == "y":
            create_doctor_interactive(prefill_name=doctor_name)
            doc_data, _ = find_doctor_by_name(doctor_name)
        else:
            print("Please add or choose an existing doctor first.")
            return

    diagnosis = input("Enter diagnosis (e.g., Tooth Decay, Cleaning, Braces): ").strip()
    while not diagnosis:
        print("Diagnosis cannot be empty.")
        diagnosis = input("Enter diagnosis: ").strip()

    while True:
        print("\nDo you have health insurance?")
        print("1. Yes")
        print("2. No")
        ins_choice = input("Choose 1 or 2: ").strip()
        if ins_choice in {"1", "2"}:
            break
        print("Please enter 1 or 2.")

    if ins_choice == "1":
        has_insurance = True
        insurance_provider = input("Insurance provider name: ").strip() or None
        insurance_number = input("Insurance ID/number: ").strip() or None
    else:
        has_insurance = False
        insurance_provider = None
        insurance_number = None

    allergies = input("Allergies (comma separated, optional): ").strip() or None
    chronic = input("Chronic diseases (comma separated, optional): ").strip() or None
    medications = input("Current medication (comma separated, optional): ").strip() or None

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    patient_id = short_uuid()

    patient = {
        "patient_id": patient_id,
        "first_name": identity["first_name"],
        "last_name": identity["last_name"],
        "full_name": identity["full_name"],
        "father_name": identity["father_name"],
        "mother_name": identity["mother_name"],
        "age": age,
        "gender": gender,
        "blood_type": blood_type,
        "phone": phone,
        "normalized_phone": normalized_phone_str(phone),
        "emergency_contact": (
            {
                "name": emergency_name,
                "phone": emergency_phone,
                "normalized_phone": normalized_phone_str(emergency_phone) if emergency_phone else None,
                "relationship": emergency_relation,
            }
            if emergency_name
            else None
        ),
        "address": address,
        "doctor": doc_data["full_name"],
        "doctor_id": doc_data["doctor_id"],
        "diagnosis": diagnosis,
        "has_insurance": has_insurance,
        "insurance_provider": insurance_provider,
        "insurance_number": insurance_number,
        "register_date": now,
        "last_visit": now,
        "days_since_last_visit": 0,
        "visit_count": 1,
        "allergies": [a.strip() for a in allergies.split(",")] if allergies else [],
        "chronic_diseases": [c.strip() for c in chronic.split(",")] if chronic else [],
        "current_medication": [m.strip() for m in medications.split(",")] if medications else [],
        "diagnosis_history": [],
    }

    save_patient_under_doctor(patient, doc_data["full_name"], diagnosis)

def add_diagnosis_interactive():
    print("\n=== Add Diagnosis / Treatment ===")
    list_doctors()
    doctor_name = input("Enter doctor name: ").strip()
    doc_data, _ = find_doctor_by_name(doctor_name)
    if not doc_data:
        print("Doctor not found. Please add the doctor first.")
        return

    patient_name = input("Enter patient full name: ").strip()
    base = doctor_folder(doc_data["full_name"])
    found_file = None

    for root, _, files in os.walk(base):
        for f in files:
            if f.lower().endswith(".json") and not f.endswith("doctor_info.json"):
                if f.lower().endswith(f"_{sanitize_name(patient_name).lower()}.json"):
                    found_file = os.path.join(root, f)
                    break
        if found_file:
            break

    if not found_file:
        print("Patient not found under this doctor.")
        return

    note = input("Enter treatment/diagnosis notes: ").strip()
    data = load_json(found_file)
    if not data:
        print("Cannot read patient file.")
        return

    last_visit_dt = datetime.strptime(data["last_visit"], "%Y-%m-%d %H:%M:%S")
    now_dt = datetime.now()
    days_passed = (now_dt - last_visit_dt).days

    data["last_visit"] = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    data["days_since_last_visit"] = days_passed
    data["visit_count"] = int(data.get("visit_count", 0)) + 1
    data.setdefault("diagnosis_history", [])
    data["diagnosis_history"].append(
        {"note": note, "date": now_dt.strftime("%Y-%m-%d %H:%M:%S"), "days_since_previous": days_passed}
    )

    safe_write_json(found_file, data)
    print(f"Diagnosis note added! ({days_passed} days since last visit) total visits: {data['visit_count']}")

def view_patient_by_identifier():
    print("\n=== View Patient ===")
    key = input("Enter patient ID, full name, or insurance number: ").strip()
    if not key:
        print("Input cannot be empty.")
        return

    matches = []
    base = DOCTORS_DIR
    for doctor_folder_name in os.listdir(base) if os.path.exists(base) else []:
        for root, _, files in os.walk(os.path.join(base, doctor_folder_name)):
            for f in files:
                if f.endswith(".json") and f != "doctor_info.json":
                    path = os.path.join(root, f)
                    data = load_json(path)
                    if not data:
                        continue
                    if (
                        data.get("patient_id") == key
                        or data.get("full_name", "").lower() == key.lower()
                        or (data.get("insurance_number") and data.get("insurance_number") == key)
                    ):
                        matches.append((data, path))

    if not matches:
        print("No matching patient found.")
        return

    if len(matches) > 1:
        print(f"Found {len(matches)} matches:")
        for i, (d, p) in enumerate(matches, start=1):
            print(
                f"{i}. {d.get('full_name')} | Doctor: {d.get('doctor')} | ID: {d.get('patient_id')} | Registered: {d.get('register_date')}"
            )
        sel = input("Choose number to view details: ").strip()
        if not sel.isdigit() or not (1 <= int(sel) <= len(matches)):
            print("Invalid selection.")
            return
        data, path = matches[int(sel) - 1]
    else:
        data, path = matches[0]

    print("\n--- Patient Details ---")
    for k, v in data.items():
        print(f"{k}: {v}")

def search_patient_general():
    print("\n=== Search Patient ===")
    term = input("Enter search term (name / city / diagnosis / phone ...): ").strip().lower()
    if not term:
        print("Search term cannot be empty.")
        return

    results = []
    base = DOCTORS_DIR
    for doctor_folder_name in os.listdir(base) if os.path.exists(base) else []:
        for root, _, files in os.walk(os.path.join(base, doctor_folder_name)):
            for f in files:
                if f.endswith(".json") and f != "doctor_info.json":
                    path = os.path.join(root, f)
                    data = load_json(path)
                    if not data:
                        continue

                    fields = [
                        data.get("full_name", ""),
                        data.get("doctor", ""),
                        data.get("diagnosis", ""),
                        data.get("address", {}).get("city", "") if isinstance(data.get("address"), dict) else "",
                        data.get("phone", ""),
                        data.get("normalized_phone", ""),
                    ]
                    joined = " ".join([str(x).lower() for x in fields if x])
                    if term in joined:
                        results.append((data, path))

    if not results:
        print("No results.")
        return

    print(f"\nFound {len(results)} result(s):")
    for i, (d, p) in enumerate(results, start=1):
        print(
            f"{i}. {d.get('full_name')} | Doctor: {d.get('doctor')} | Diagnosis: {d.get('diagnosis')} | Last visit: {d.get('last_visit')} | ID: {d.get('patient_id')}"
        )

    choice = input("Enter number to view full record or press Enter to return: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(results):
        data, path = results[int(choice) - 1]
        print("\n--- Patient Details ---")
        for k, v in data.items():
            print(f"{k}: {v}")

def list_all_patients():
    print("\n=== List of All Patients ===")
    base = DOCTORS_DIR
    found = False
    for doctor_folder_name in os.listdir(base) if os.path.exists(base) else []:
        for root, _, files in os.walk(os.path.join(base, doctor_folder_name)):
            for f in files:
                if f.endswith(".json") and f != "doctor_info.json":
                    path = os.path.join(root, f)
                    data = load_json(path)
                    if data:
                        found = True
                        full_name = data.get('full_name') or (data.get('first_name','') + ' ' + data.get('last_name','')).strip()
                        print(
                            f"- {full_name} | Doctor: {data.get('doctor')} | Diagnosis: {data.get('diagnosis')} | ID: {data.get('patient_id')}"
                        )
    # also scan optional loose patients
    if os.path.exists(PATIENTS_DIR):
        for root, _, files in os.walk(PATIENTS_DIR):
            for f in files:
                if f.endswith(".json"):
                    data = load_json(os.path.join(root, f))
                    if data:
                        found = True
                        full_name = data.get('full_name') or (data.get('first_name','') + ' ' + data.get('last_name','')).strip()
                        print(
                            f"- {full_name} | Doctor: {data.get('doctor')} | Diagnosis: {data.get('diagnosis')} | ID: {data.get('patient_id')}"
                        )
    if not found:
        print("No patients found.")

# ---------- appointments ----------
def load_appointments():
    data = load_json(APPOINTMENTS_FILE)
    return data or []

def save_appointments(appts):
    ensure_dir(os.path.dirname(APPOINTMENTS_FILE))
    safe_write_json(APPOINTMENTS_FILE, appts)

def parse_datetime_input(inp: str):
    try:
        return datetime.strptime(inp.strip(), "%Y-%m-%d %H:%M")
    except Exception:
        return None

def check_appointment_conflict(doctor_id: str, start_dt: datetime, end_dt: datetime, ignore_appt_id: str = None):
    appts = load_appointments()
    for a in appts:
        if a.get("doctor_id") != doctor_id:
            continue
        if ignore_appt_id and a.get("appointment_id") == ignore_appt_id:
            continue
        a_start = datetime.strptime(a["start"], "%Y-%m-%d %H:%M")
        a_end = datetime.strptime(a["end"], "%Y-%m-%d %H:%M")
        if start_dt < a_end and end_dt > a_start:
            return True, a
    return False, None

def add_appointment_interactive():
    print("\n=== Add Appointment ===")
    list_doctors()
    doctor_name = input("Doctor full name: ").strip()
    doc_data, _ = find_doctor_by_name(doctor_name)
    if not doc_data:
        print("Doctor not found.")
        return

    patient_id_or_name = input("Enter patient ID or full name: ").strip()
    patient_path = None
    patient_data = None
    base = doctor_folder(doc_data["full_name"])

    for root, _, files in os.walk(base):
        for f in files:
            if f.endswith(".json") and f != "doctor_info.json":
                if f.startswith(patient_id_or_name) or f.lower().endswith(
                    f"_{sanitize_name(patient_id_or_name).lower()}.json"
                ):
                    patient_path = os.path.join(root, f)
                    patient_data = load_json(patient_path)
                    break
        if patient_data:
            break

    if not patient_data:
        print("Patient not found under this doctor.")
        return

    start_inp = input("Enter appointment start (YYYY-MM-DD HH:MM): ").strip()
    start_dt = parse_datetime_input(start_inp)
    if not start_dt:
        print("Invalid start datetime format.")
        return

    end_inp = input("Enter appointment end   (YYYY-MM-DD HH:MM): ").strip()
    end_dt = parse_datetime_input(end_inp)
    if not end_dt or end_dt <= start_dt:
        print("Invalid end datetime (must be after start).")
        return

    conflict, existing = check_appointment_conflict(doc_data["doctor_id"], start_dt, end_dt)
    if conflict:
        print("Conflict with existing appointment:")
        print(existing)
        return

    appt = {
        "appointment_id": short_uuid(),
        "doctor_id": doc_data["doctor_id"],
        "doctor_name": doc_data["full_name"],
        "patient_id": patient_data["patient_id"],
        "patient_name": patient_data["full_name"],
        "start": start_dt.strftime("%Y-%m-%d %H:%M"),
        "end": end_dt.strftime("%Y-%m-%d %H:%M"),
    }

    appts = load_appointments()
    appts.append(appt)
    save_appointments(appts)
    print("Appointment scheduled:", appt["appointment_id"])

def view_appointments_interactive():
    appts = load_appointments()
    if not appts:
        print("No appointments.")
        return
    print("\n=== Appointments ===")
    for a in appts:
        print(f"- {a['appointment_id']} | {a['doctor_name']} | {a['patient_name']} | {a['start']} - {a['end']}")

def edit_appointment_interactive():
    print("\n=== Edit Appointment (Change Doctor / Time) ===")
    appts = load_appointments()
    if not appts:
        print("No appointments to edit.")
        return

    for i, a in enumerate(appts, start=1):
        print(f"{i}. {a['appointment_id']} | {a['doctor_name']} | {a['patient_name']} | {a['start']} - {a['end']}")
    appt_id = input("Enter appointment_id to edit: ").strip()
    target = None
    idx = -1
    for i, a in enumerate(appts):
        if a.get("appointment_id") == appt_id:
            target = a
            idx = i
            break
    if target is None:
        print("Appointment not found.")
        return

    print("\n1) Change Doctor\n2) Change Time\n3) Both\n4) Cancel")
    choice = input("Choose: ").strip()

    # change doctor
    if choice in {"1", "3"}:
        list_doctors()
        new_doc_name = input("Enter new doctor full name: ").strip()
        doc_data, _ = find_doctor_by_name(new_doc_name)
        if not doc_data:
            print("Doctor not found.")
            return
        target["doctor_id"] = doc_data["doctor_id"]
        target["doctor_name"] = doc_data["full_name"]

    # change time
    if choice in {"2", "3"}:
        start_inp = input("Enter new start (YYYY-MM-DD HH:MM): ").strip()
        new_start = parse_datetime_input(start_inp)
        if not new_start:
            print("Invalid start format.")
            return
        end_inp = input("Enter new end   (YYYY-MM-DD HH:MM): ").strip()
        new_end = parse_datetime_input(end_inp)
        if not new_end or new_end <= new_start:
            print("Invalid end (must be after start).")
            return
        conflict, existing = check_appointment_conflict(target["doctor_id"], new_start, new_end, ignore_appt_id=target["appointment_id"])
        if conflict:
            print("Conflict with existing appointment:", existing)
            return
        target["start"] = new_start.strftime("%Y-%m-%d %H:%M")
        target["end"] = new_end.strftime("%Y-%m-%d %H:%M")

    appts[idx] = target
    save_appointments(appts)
    print("Appointment updated.")

# ---------- menu ----------
def main():
    ensure_dir(BASE_DIR)
    ensure_dir(DOCTORS_DIR)
    # optional loose patients folder
    ensure_dir(PATIENTS_DIR)

    while True:
        print("\n=== Dental Management System ===")
        print("1. Add Doctor")
        print("2. Add Patient")
        print("3. Add Diagnosis/Treatment")
        print("4. Manage Shifts")
        print("5. Search Patient")
        print("6. View Patient")
        print("7. View All Doctors")
        print("8. View All Patients")
        print("9. Appointments - Add")
        print("10. Appointments - View")
        print("11. Appointments - Edit")
        print("12. Exit")

        choice = input("Choose from 1 - 12: ").strip()

        if choice == "1":
            create_doctor_interactive()
        elif choice == "2":
            add_patient_interactive()
        elif choice == "3":
            add_diagnosis_interactive()
        elif choice == "4":
            manage_shifts_interactive()
        elif choice == "5":
            search_patient_general()
        elif choice == "6":
            view_patient_by_identifier()
        elif choice == "7":
            list_doctors()
        elif choice == "8":
            list_all_patients()
        elif choice == "9":
            add_appointment_interactive()
        elif choice == "10":
            view_appointments_interactive()
        elif choice == "11":
            edit_appointment_interactive()
        elif choice == "12":
            print("Goodbye.")
            break
        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    main()
