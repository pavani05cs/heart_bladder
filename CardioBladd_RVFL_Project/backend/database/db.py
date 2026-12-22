"""
Database management module for CardioBladd-RVFL CDSS.
SQLite-based storage for user authentication, doctor profiles, and patient diagnostic records.
"""

import sqlite3
import hashlib
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "medico.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str, salt: str = "rvfl_salt_2026") -> str:
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Research Author',
            institution TEXT DEFAULT 'Narasaraopeta Engineering College',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Patient Diagnoses History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS diagnoses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            patient_id TEXT NOT NULL,
            patient_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            disease_type TEXT NOT NULL,
            prediction INTEGER NOT NULL,
            prediction_label TEXT NOT NULL,
            confidence REAL NOT NULL,
            risk_level TEXT NOT NULL,
            input_features TEXT NOT NULL,
            multi_model_results TEXT NOT NULL,
            feature_importance TEXT NOT NULL,
            clinical_notes TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    # Migrate legacy demo accounts if they exist with old titles
    legacy_migrations = [
        ("pavani_r", "Pavani Ravulapalli", "Research Author & Frontend Developer", "Narasaraopeta Engineering College (Autonomous)", hash_password("admin123"), "dr_pavani"),
        ("mounika_m", "M. Mounika", "Lead Research Author", "Narasaraopeta Engineering College", hash_password("admin123"), "dr_mounika"),
        ("karthik_k", "Karthik Kama", "Research Author", "Narasaraopeta Engineering College", hash_password("research123"), "dr_karthik"),
    ]
    for new_user, full_name, role, inst, pw_hash, old_user in legacy_migrations:
        cursor.execute("""
            UPDATE users SET username = ?, full_name = ?, role = ?, institution = ?, password_hash = ?
            WHERE username = ?
        """, (new_user, full_name, role, inst, pw_hash, old_user))

    # Insert default demo accounts if not exists
    cursor.execute("SELECT id FROM users WHERE username = ?", ("pavani_r",))
    if not cursor.fetchone():
        demo_users = [
            (
                "pavani_r",
                "pavaniravulapalli2005@gmail.com",
                hash_password("admin123"),
                "Pavani Ravulapalli",
                "Research Author & Frontend Developer",
                "Narasaraopeta Engineering College (Autonomous)"
            ),
            (
                "mounika_m",
                "medurimounika05@gmail.com",
                hash_password("admin123"),
                "M. Mounika",
                "Lead Research Author",
                "Narasaraopeta Engineering College"
            ),
            (
                "karthik_k",
                "kamakarthik98@gmail.com",
                hash_password("research123"),
                "Karthik Kama",
                "Research Author",
                "Narasaraopeta Engineering College"
            ),
            (
                "dr_sireesha",
                "sireeshamoturi@gmail.com",
                hash_password("guide123"),
                "Dr. Sireesha Moturi",
                "Faculty Guide",
                "Dept of CSE, Narasaraopeta Engineering College"
            )
        ]
        cursor.executemany("""
            INSERT INTO users (username, email, password_hash, full_name, role, institution)
            VALUES (?, ?, ?, ?, ?, ?)
        """, demo_users)

    # Insert sample seed diagnostic records if empty
    cursor.execute("SELECT COUNT(*) as count FROM diagnoses")
    row = cursor.fetchone()
    if row and row["count"] == 0:
        sample_records = [
            (
                1,
                "PT-2026-0812",
                "Eleanor Vance",
                58,
                "Female",
                "Heart Disease",
                1,
                "Heart Disease Detected",
                97.8,
                "High",
                json.dumps({"age": 58, "sex": 0, "cp": 2, "trestbps": 150, "chol": 283, "fbs": 1, "restecg": 1, "thalach": 162, "exang": 0, "oldpeak": 1.0, "slope": 1, "ca": 0, "thal": 2}),
                json.dumps({"RVFL": {"pred": 1, "conf": 97.8}, "DNN": {"pred": 1, "conf": 81.2}, "RNN": {"pred": 1, "conf": 72.0}, "MLP": {"pred": 1, "conf": 93.4}, "ELM": {"pred": 1, "conf": 95.0}}),
                json.dumps([{"feature": "Serum Cholesterol", "impact": "+24%"}, {"feature": "Resting BP", "impact": "+18%"}, {"feature": "Age", "impact": "+15%"}]),
                "Patient presenting with atypical chest tightness on exertion. Coronary CT angiography recommended."
            ),
            (
                1,
                "PT-2026-0934",
                "Arthur Pendelton",
                64,
                "Male",
                "Bladder Cancer",
                1,
                "Bladder Cancer Detected",
                88.4,
                "Critical",
                json.dumps({"age": 64, "gender": 1, "smoking_history": 2, "hematuria_rbc": 2, "wbc_count": 12.5, "urinary_protein": 2, "specific_gravity": 1.018, "serum_creatinine": 1.4, "bun": 26.0, "alkaline_phosphatase": 168.0, "epithelial_cells": 2, "family_history": 1}),
                json.dumps({"RVFL": {"pred": 1, "conf": 88.4}, "DNN": {"pred": 1, "conf": 80.5}, "RNN": {"pred": 1, "conf": 71.3}, "MLP": {"pred": 1, "conf": 79.0}, "ELM": {"pred": 1, "conf": 82.1}}),
                json.dumps([{"feature": "Gross Hematuria (RBC)", "impact": "+35%"}, {"feature": "Heavy Smoking Exposure", "impact": "+28%"}, {"feature": "Atypical Epithelial Cells", "impact": "+22%"}]),
                "Gross hematuria noted in urinalysis. Urgent rigid cystoscopy and urine cytology requested."
            ),
            (
                1,
                "PT-2026-0541",
                "Sarah Connor",
                42,
                "Female",
                "Heart Disease",
                0,
                "Healthy / Negative",
                98.9,
                "Low",
                json.dumps({"age": 42, "sex": 0, "cp": 0, "trestbps": 118, "chol": 192, "fbs": 0, "restecg": 0, "thalach": 172, "exang": 0, "oldpeak": 0.2, "slope": 0, "ca": 0, "thal": 1}),
                json.dumps({"RVFL": {"pred": 0, "conf": 98.9}, "DNN": {"pred": 0, "conf": 85.0}, "RNN": {"pred": 0, "conf": 75.0}, "MLP": {"pred": 0, "conf": 94.2}, "ELM": {"pred": 0, "conf": 96.0}}),
                json.dumps([{"feature": "Normal Resting BP", "impact": "-25%"}, {"feature": "Optimal Cholesterol", "impact": "-22%"}, {"feature": "Normal Exercise ECG", "impact": "-20%"}]),
                "Routine pre-employment cardiovascular checkup. Excellent cardio-respiratory reserve."
            )
        ]
        cursor.executemany("""
            INSERT INTO diagnoses (
                user_id, patient_id, patient_name, age, gender, disease_type,
                prediction, prediction_label, confidence, risk_level,
                input_features, multi_model_results, feature_importance, clinical_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_records)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at", DB_PATH)
