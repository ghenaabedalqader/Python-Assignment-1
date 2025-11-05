# 🦷 Dental Clinic Management System

## 📄 Overview
A **Python-based console application** that manages doctors, patients, and appointments in a small dental clinic.  
It is designed for **educational purposes** (COE203 – Advanced Python, Weeks 1–3), and uses only **Python’s standard libraries** — no external dependencies.

The system demonstrates:
- File handling and JSON data persistence  
- Data organization using folders and subfolders  
- Input validation (phones, gender, blood type, etc.)  
- UUID for unique identification  
- Date and time handling with `datetime`  
- Loops, conditions, and modular functions  

---

## ⚙️ Features

### 👩‍⚕️ Doctors
- Add a new doctor (name, specialty, phone, email)  
- Automatically saved as JSON in `Dental_Clinic/Doctors/`  
- Each doctor has a unique ID and personal folder  

### 🧍‍♂️ Patients
- Add a new patient (name, address, age, gender, blood type, phone, insurance, emergency contact)  
- Assign to a doctor and diagnosis  
- Each patient gets a JSON file under their doctor’s folder  
- Data stored with creation date and visit count  

### 📅 Appointments
- Add new appointments (doctor, patient, start → end time)  
- Edit existing appointments (change doctor or time)  
- View all scheduled appointments  
- Avoids overlapping appointment times  

### 🔍 Search & View
- **Search Patient:** find any patient by name, phone, city, or diagnosis  
- **View Patient:** open one exact patient using ID, full name, or insurance number  

### 🧾 File Organization
All data is stored automatically in a structured hierarchy:  
```
Dental_Clinic/
 ├─ Doctors/
 │   ├─ <Doctor_Name>/
 │   │   ├─ doctor_info.json
 │   │   └─ <Diagnosis>/
 │   │       └─ <Patient_ID>_<Patient_Name>.json
 ├─ appointments.json
 └─ doctors_shifts.json
```

---

## 🧠 Data Models

### Doctor
```json
{
  "doctor_id": "8f1b8e2e-65da-4c19-800c-4268084010d7",
  "full_name": "Kero Turk",
  "specialty": "Surgical",
  "phone": "+905555555555",
  "email": "doctor@example.com",
  "created_at": "2025-11-05 20:14:22"
}
```

### Patient
```json
{
  "patient_id": "acb0b5e1-12fa-4c33-9d5f-b62d9e682f20",
  "full_name": "Mohannad Turkman",
  "age": "25",
  "gender": "M",
  "blood_type": "O+",
  "phone": "+905555555555",
  "doctor": "Kero Turk",
  "diagnosis": "Tooth Decay",
  "has_insurance": true,
  "register_date": "2025-11-05 20:25:14"
}
```

### Appointment
```json
{
  "appointment_id": "e3f1d901-84b9-4d7d-a8c3-4a7e24e9a2f5",
  "doctor_id": "8f1b8e2e-65da-4c19-800c-4268084010d7",
  "patient_id": "acb0b5e1-12fa-4c33-9d5f-b62d9e682f20",
  "doctor_name": "Kero Turk",
  "patient_name": "Mohannad Turkman",
  "start": "2025-11-06 10:00",
  "end": "2025-11-06 10:30",
  "duration_min": 30,
  "status": "Scheduled"
}
```

---

## 🧩 Technologies Used  
- `os` → folder management  
- `json` → reading and writing data  
- `uuid` → unique IDs for doctors, patients, appointments  
- `datetime` → appointment timing and logging  
- `while`, `if`, `for`, `try/except` → flow control and validation  

---

## ▶️ How to Run
1. Make sure Python 3.8+ is installed.  
2. Place `dental.py` and this `README.md` in the same folder.  
3. Run the application:
   ```bash
   python dental.py
   ```
4. Follow the on-screen instructions from the main menu.

---

## 📚 Author & License
This project was developed for educational use as part of the **Advanced Python Course (COE203)**.  
 2025 – All rights reserved for academic evaluation purposes only.
