import os
import json
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.preprocessing import LabelEncoder
from scipy import sparse

# CONFIG
DATA_PATH = "data/drugs.csv" 
OUT_DIR = "models"
os.makedirs(OUT_DIR, exist_ok=True)

print(f"Loading data from {DATA_PATH}...")
try:
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.lower().strip() for c in df.columns]
except FileNotFoundError:
    print("❌ Error: drugs.csv not found.")
    exit()

# --- 1. TRAIN SVM (Symptom -> Condition) ---
print("Training SVM for Condition Prediction...")

# Combine text columns
text_cols = ["medical_condition", "side_effects", "drug_name"]
df['combined_text'] = df[text_cols].fillna('').astype(str).agg(' '.join, axis=1)

# Filter valid data
df = df[df['medical_condition'].notna() & (df['medical_condition'] != "")]

# Encode Labels
le = LabelEncoder()
y = le.fit_transform(df['medical_condition'])

# --- THE FIX IS HERE (ngram_range) ---
# ngram_range=(1,2) -> Learns "Type 1" as a specific phrase
tfidf = TfidfVectorizer(stop_words='english', max_features=5000, ngram_range=(1, 2))
X = tfidf.fit_transform(df['combined_text'])

# Train SVM
svm = LinearSVC(class_weight='balanced', random_state=42)
svm.fit(X, y)

# Save SVM Artifacts
joblib.dump(svm, os.path.join(OUT_DIR, "svm_condition.joblib"))
joblib.dump(tfidf, os.path.join(OUT_DIR, "tfidf_condition.joblib"))
with open(os.path.join(OUT_DIR, "le_condition.json"), "w") as f:
    json.dump({"classes": le.classes_.tolist()}, f)

# --- 2. BUILD RETRIEVAL ENGINE ---
print("Building Drug Retrieval Engine...")
# We vectorise condition + description for matching
doc_text = df['medical_condition'] + " " + df['medical_condition_description'].fillna('')

# We use the same ngram trick here for better retrieval matching
vec_recom = TfidfVectorizer(stop_words='english', max_features=5000, ngram_range=(1, 2))
X_docs = vec_recom.fit_transform(doc_text)

joblib.dump(vec_recom, os.path.join(OUT_DIR, "tfidf_recom.joblib"))
sparse.save_npz(os.path.join(OUT_DIR, "docs_matrix.npz"), X_docs)
df.to_pickle(os.path.join(OUT_DIR, "drugs_processed.pkl"))

print("✅ Training Complete (with Bigrams)!")