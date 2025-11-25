import pandas as pd
import os
import numpy as np

# --- CONFIG ---
DATA_PATH = "data/drugs.csv"
TARGET_GENERAL_COUNT = 800  # We force 800 rows of 'General' to make the AI learn it

# --- 1. THE PATTERNS ---
general_inputs = [
    # GREETINGS
    "hi", "hello", "hey", "good morning", "good evening", "good afternoon",
    "hi there", "hello bot", "hey assistant", "greetings", "yo", "sup",
    "is anyone there?", "are you real?", "start chat", "hola", "namaste",
    
    # ASKING FOR HELP / INTRO
    "help", "i need help", "can you help me?", "what can you do?",
    "how does this work?", "guide me", "instructions", "what is this?",
    "who are you?", "tell me about yourself", "assist me", "menu",
    
    # GRATITUDE / CLOSING
    "thank you", "thanks", "thanks a lot", "thank you so much",
    "bye", "goodbye", "see you", "exit", "quit", "stop", "done",
    "that helps", "awesome thanks", "ok bye", "cya",
    
    # SHORT / UNCLEAR / FILLERS
    "ok", "okay", "yes", "no", "maybe", "cool", "nice", "wow",
    "test", "testing", "123", "abc", "...", "?", "!",
    "idk", "whatever", "fine", "sure", "alright",
    
    # SYSTEM COMMANDS (Fake)
    "reset", "restart", "login", "logout", "signup", "admin",
    
    # PERSONAL / OFF-TOPIC
    "how are you", "what is your name", "are you a human", "are you a robot",
    "what is the time", "tell me a joke", "sing a song", "i am bored",
    "who created you", "where do you live"
]

def update_dataset():
    if not os.path.exists(DATA_PATH):
        print(f"❌ Error: {DATA_PATH} not found. Please restore original file first.")
        return

    print(f"📂 Loading {DATA_PATH}...")
    df = pd.read_csv(DATA_PATH)

    # 1. CLEANUP (Remove old 'General' if exists)
    if "General" in df['medical_condition'].unique():
        print("🧹 Removing old 'General' rows to start fresh...")
        df = df[df['medical_condition'] != "General"]

    # 2. CREATE BASE GENERAL DATA
    # Create one row for each input pattern
    base_df = pd.DataFrame({
        "medical_condition": ["General"] * len(general_inputs),
        "medical_condition_description": ["General conversational interaction"] * len(general_inputs),
        # Crucial: Add the input text to the 'medical_condition' column too or a description
        # But our trainer uses 'combined_text', so let's put the pattern in 'medical_condition_description' 
        # AND 'drug_name' to ensure it's picked up by the vectorizer.
        "drug_name": general_inputs,  
        "side_effects": [""] * len(general_inputs),
        "generic_name": [""] * len(general_inputs),
        "drug_classes": [""] * len(general_inputs),
        "rating": [0] * len(general_inputs),
        "no_of_reviews": [0] * len(general_inputs),
    })

    # 3. OVERSAMPLING (The Fix)
    # We repeat the base dataframe until we reach ~TARGET_GENERAL_COUNT
    current_count = len(base_df)
    multiplier = int(np.ceil(TARGET_GENERAL_COUNT / current_count))
    
    print(f"⚖️ Boosting 'General' class: Multiplying {current_count} patterns by {multiplier}x...")
    
    final_general_df = pd.concat([base_df] * multiplier, ignore_index=True)
    # Trim to exact target if needed (optional, but clean)
    final_general_df = final_general_df.head(TARGET_GENERAL_COUNT)

    # 4. MERGE & SAVE
    # Ensure columns align
    common_cols = df.columns.intersection(final_general_df.columns)
    df_updated = pd.concat([df, final_general_df[common_cols]], ignore_index=True)
    
    # Fill any NaNs
    df_updated = df_updated.fillna("")

    df_updated.to_csv(DATA_PATH, index=False)
    
    print(f"✅ Success! Added {len(final_general_df)} 'General' rows.")
    print(f"📊 Total Dataset Size: {len(df_updated)}")
    print("🚀 NEXT: Run 'python train_model.py' immediately.")

if __name__ == "__main__":
    update_dataset()