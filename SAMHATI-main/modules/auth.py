import pandas as pd
import os
import hashlib

USER_DB = "users.csv"

def init_users_db():
    if not os.path.exists(USER_DB):
        df = pd.DataFrame(columns=["username", "password", "role"])
        # Create a default admin
        admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
        df.loc[0] = ["admin", admin_pass, "admin"]
        df.to_csv(USER_DB, index=False)

def load_users():
    if not os.path.exists(USER_DB): init_users_db()
    return pd.read_csv(USER_DB)

def signup_user(username, password, role="patient"):
    if not username or not password: return False, "Empty fields"
    df = load_users()
    if username in df['username'].values:
        return False, "User already exists"
    
    hashed = hashlib.sha256(password.encode()).hexdigest()
    new_user = pd.DataFrame([{"username": username, "password": hashed, "role": role}])
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USER_DB, index=False)
    return True, "User created"

def login_user(username, password):
    df = load_users()
    hashed = hashlib.sha256(password.encode()).hexdigest()
    user = df[(df['username'] == username) & (df['password'] == hashed)]
    if not user.empty:
        return user.iloc[0].to_dict(), "Success"
    return None, "Invalid credentials"