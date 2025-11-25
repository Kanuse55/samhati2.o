import pandas as pd
import os
from datetime import datetime

APP_DB = "appointments.csv"

def init_appointments_db():
    if not os.path.exists(APP_DB):
        df = pd.DataFrame(columns=["id", "patient", "doctor", "condition", "status", "timestamp"])
        df.to_csv(APP_DB, index=False)

def request_appointment(patient, doctor, condition):
    if not os.path.exists(APP_DB): init_appointments_db()
    df = pd.read_csv(APP_DB)
    
    new_id = len(df) + 1
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_row = pd.DataFrame([{
        "id": new_id, "patient": patient, "doctor": doctor, 
        "condition": condition, "status": "Pending", "timestamp": timestamp
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(APP_DB, index=False)
    return True

def get_doctor_appointments(doctor_name):
    if not os.path.exists(APP_DB): init_appointments_db()
    df = pd.read_csv(APP_DB)
    return df[df['doctor'] == doctor_name]

def get_patient_appointments(patient_name):
    if not os.path.exists(APP_DB): init_appointments_db()
    df = pd.read_csv(APP_DB)
    return df[df['patient'] == patient_name]

def update_status(appt_id, status):
    df = pd.read_csv(APP_DB)
    df.loc[df['id'] == appt_id, 'status'] = status
    df.to_csv(APP_DB, index=False)

def delete_appointment(appt_id):
    df = pd.read_csv(APP_DB)
    df = df[df['id'] != appt_id]
    df.to_csv(APP_DB, index=False)