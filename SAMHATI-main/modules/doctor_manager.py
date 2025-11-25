import pandas as pd
import os

DOCTORS_FILE = "doctors.csv"

def init_doctors_db():
    """Creates a dummy doctor database if missing."""
    if not os.path.exists(DOCTORS_FILE):
        data = {
            "username": ["Dr. Alex", "Dr. Smith", "Dr. House", "Dr. Joy", "Dr. Strange"],
            "specialty": ["Dermatology", "General Medicine", "Neurology", "Psychiatry", "Surgery"],
            "status": ["Available", "Available", "Busy", "Available", "Available"]
        }
        df = pd.DataFrame(data)
        df.to_csv(DOCTORS_FILE, index=False)

def get_all_doctors(search_query=None):
    """
    Returns all available doctors.
    If search_query is provided, filters by Name or Specialty.
    """
    if not os.path.exists(DOCTORS_FILE):
        init_doctors_db()
    
    df = pd.read_csv(DOCTORS_FILE)
    
    # Apply Search Filter (if user typed something)
    if search_query:
        query = search_query.lower()
        # Check if query matches Name OR Specialty
        mask = (
            df['username'].str.lower().str.contains(query) | 
            df['specialty'].str.lower().str.contains(query)
        )
        df = df[mask]
        
    return df

def get_doctor_status(username):
    """Helper to get a specific doctor's status for the dashboard"""
    if not os.path.exists(DOCTORS_FILE): return "Available"
    df = pd.read_csv(DOCTORS_FILE)
    user_row = df[df['username'] == username]
    if not user_row.empty:
        return user_row.iloc[0]['status']
    return "Available"

def update_doctor_status(username, status):
    if not os.path.exists(DOCTORS_FILE): return False
    df = pd.read_csv(DOCTORS_FILE)
    
    if username in df['username'].values:
        df.loc[df['username'] == username, 'status'] = status
        df.to_csv(DOCTORS_FILE, index=False)
        return True
    return False

def register_doctor_profile(username, specialty):
    if not os.path.exists(DOCTORS_FILE): init_doctors_db()
    df = pd.read_csv(DOCTORS_FILE)
    
    if username not in df['username'].values:
        new_row = pd.DataFrame([{"username": username, "specialty": specialty, "status": "Available"}])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(DOCTORS_FILE, index=False)