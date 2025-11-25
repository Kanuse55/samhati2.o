import os
import json
import joblib
import pandas as pd
import numpy as np
from scipy import sparse

# Paths
MODEL_DIR = "models"
_models = {}

# --- A. HARD-CODED GREETINGS (The "Pre-Filter") ---

GREETINGS = {
    # Standard
    "hi", "hello", "hey", "greetings", "sup", "yo", "hola",
    "thank you", "thanks", "thx", "bye", "goodbye", "ok", "okay",
    "help", "menu", "restart", "test", "bot", "good morning", "good evening",
    
    # Typos & Slang (The new part)
    "hii", "hiii", "helo", "hlo", "hru", "how r u", "hey there",
    "tks", "tnx", "k", "kk", "yep", "nope", "na", "yeah", "cool"
}
def load_models():
    """Loads models into memory only once."""
    if not _models:
        try:
            _models['svm'] = joblib.load(os.path.join(MODEL_DIR, "svm_condition.joblib"))
            _models['tfidf'] = joblib.load(os.path.join(MODEL_DIR, "tfidf_condition.joblib"))
            with open(os.path.join(MODEL_DIR, "le_condition.json"), "r") as f:
                _models['le_classes'] = json.load(f)['classes']
            _models['df'] = pd.read_pickle(os.path.join(MODEL_DIR, "drugs_processed.pkl"))
            print("✅ Models loaded successfully.")
        except Exception as e:
            print(f"⚠️ Error loading models: {e}")

def predict_condition(user_text):
    """
    Robust Prediction Logic:
    1. Check for Greetings (Instant return)
    2. Check for 'Zero Vector' (Unknown words -> General)
    3. Run SVM Prediction
    """
    if not _models: load_models()
    
    clean_text = str(user_text).lower().strip()

    # --- CHECK 1: IS IT JUST A GREETING? ---
    # If the user input is EXACTLY a greeting word (e.g. "hi")
    if clean_text in GREETINGS:
        return "General"
    
    # If the user input contains ONLY greeting words (e.g. "hi thanks")
    if all(word in GREETINGS for word in clean_text.split()):
        return "General"

    # --- CHECK 2: DOES THE MODEL KNOW THESE WORDS? ---
    try:
        vec = _models['tfidf'].transform([clean_text])
        
        # If sum is 0, it means NO medical words were found.
        # Example: user typed "I want to buy a car" -> Model knows none of these words -> 0.0
        if vec.sum() == 0:
            return "General"

        # --- CHECK 3: RUN AI ---
        pred_idx = _models['svm'].predict(vec)[0]
        condition = _models['le_classes'][pred_idx]
        return condition

    except Exception as e:
        print(f"Prediction Error: {e}")
        return "General"

def get_recommendations(condition, df=None):
    if not _models: load_models()
    data = _models['df']
    
    recs = data[data['medical_condition'] == condition].copy()
    
    if recs.empty: return pd.DataFrame()
        
    recs['rating'] = pd.to_numeric(recs['rating'], errors='coerce')
    recs['no_of_reviews'] = pd.to_numeric(recs['no_of_reviews'], errors='coerce')
    recs['trust_score'] = recs['rating'] * np.log1p(recs['no_of_reviews'])
    
    return recs.sort_values(by='trust_score', ascending=False).head(10)