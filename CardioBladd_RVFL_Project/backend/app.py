"""
CardioBladd-RVFL CDSS - Flask REST API Backend
Serves machine learning predictions, explainable AI analytics, authentication, and clinical dashboard metrics.
Paper: 'Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis'
Authors: M. Mounika, Pavani Ravulapalli, Karthik Kama, et al.
"""

import os
import sys
import json
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Add current and parent directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import init_db, get_connection, hash_password
from models.rvfl import cdss_engine
from models.explainability import generate_patient_narrative
from models.chatbot import generate_chat_reply
from data.reference_ranges import (
    PAPER_METRICS,
    HEART_FEATURES_METADATA,
    BLADDER_FEATURES_METADATA,
    PRESET_CASES
)

# Paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Initialize database on startup
init_db()

# -------------------------------------------------------------
# FRONTEND STATIC ROUTES (Direct Full-Stack Web Server)
# -------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:path>")
def static_proxy(path):
    file_path = os.path.join(FRONTEND_DIR, path)
    if os.path.exists(file_path):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")

# -------------------------------------------------------------
# REST API ENDPOINTS
# -------------------------------------------------------------
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "CardioBladd-RVFL CDSS API",
        "version": "2.4.0",
        "models": {
            "RVFL_Heart": "Active (Benchmark: 98.54%)",
            "RVFL_Bladder": "Active (Benchmark: 86.54%)",
            "Multi_Model_Ensemble": "Ready (DNN, RNN, MLP, ELM)"
        },
        "timestamp": datetime.now().isoformat()
    })

@app.route("/api/paper/metrics", methods=["GET"])
def get_paper_metrics():
    """Returns exact benchmark tables and research paper metadata."""
    return jsonify(PAPER_METRICS)

@app.route("/api/metadata/features", methods=["GET"])
def get_features_metadata():
    """Returns clinical reference ranges and input schema for frontend forms."""
    return jsonify({
        "heart": HEART_FEATURES_METADATA,
        "bladder": BLADDER_FEATURES_METADATA
    })

@app.route("/api/presets/<disease>", methods=["GET"])
def get_presets(disease):
    """Returns preset test cases for one-click diagnosis testing."""
    disease = disease.lower()
    if disease in PRESET_CASES:
        return jsonify({"disease": disease, "cases": PRESET_CASES[disease]})
    return jsonify({"error": "Unknown disease type. Use 'heart' or 'bladder'"}), 400

@app.route("/api/predict/heart", methods=["POST"])
def predict_heart():
    """Run RVFL prediction for cardiovascular disease."""
    payload = request.get_json() or {}
    try:
        result = cdss_engine.predict_heart(payload)
        patient_name = payload.get("patient_name", "Clinical Subject")
        age = payload.get("age", 55)
        gender = "Male" if int(payload.get("sex", 1)) == 1 else "Female"
        
        narrative = generate_patient_narrative(
            disease_type="Heart Disease",
            patient_name=patient_name,
            age=age,
            gender=gender,
            prediction_label=result["prediction_label"],
            risk_percentage=result["risk_percentage"],
            top_features=result["top_features"]
        )
        result["narrative"] = narrative
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/api/predict/bladder", methods=["POST"])
def predict_bladder():
    """Run RVFL prediction for bladder cancer."""
    payload = request.get_json() or {}
    try:
        result = cdss_engine.predict_bladder(payload)
        patient_name = payload.get("patient_name", "Clinical Subject")
        age = payload.get("age", 63)
        gender = "Male" if int(payload.get("gender", 1)) == 1 else "Female"

        narrative = generate_patient_narrative(
            disease_type="Bladder Cancer",
            patient_name=patient_name,
            age=age,
            gender=gender,
            prediction_label=result["prediction_label"],
            risk_percentage=result["risk_percentage"],
            top_features=result["top_features"]
        )
        result["narrative"] = narrative
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

# -------------------------------------------------------------
# AUTHENTICATION API
# -------------------------------------------------------------
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"success": False, "error": "Username and password required"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    pw_hash = hash_password(password)
    cursor.execute("""
        SELECT id, username, email, full_name, role, institution
        FROM users
        WHERE (username = ? OR email = ?) AND password_hash = ?
    """, (username, username, pw_hash))
    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({
            "success": True,
            "user": {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "full_name": user["full_name"],
                "role": user["role"],
                "institution": user["institution"]
            },
            "token": f"rvfl_jwt_{user['id']}_{int(datetime.now().timestamp())}"
        })
    return jsonify({"success": False, "error": "Invalid medical credentials or password"}), 401

@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    full_name = data.get("full_name", "").strip()
    role = data.get("role", "Research Author").strip()
    institution = data.get("institution", "Narasaraopeta Engineering College").strip()

    if not username or not email or not password or not full_name:
        return jsonify({"success": False, "error": "All required fields must be filled"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, full_name, role, institution)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (username, email, hash_password(password), full_name, role, institution))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        return jsonify({
            "success": True,
            "message": "Research account created successfully",
            "user": {
                "id": user_id,
                "username": username,
                "email": email,
                "full_name": full_name,
                "role": role,
                "institution": institution
            },
            "token": f"rvfl_jwt_{user_id}_{int(datetime.now().timestamp())}"
        })
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"success": False, "error": "Username or Email already registered"}), 409

@app.route("/api/auth/demo-users", methods=["GET"])
def get_demo_users():
    return jsonify({
        "demo_accounts": [
            {
                "username": "pavani_r",
                "name": "Pavani Ravulapalli",
                "role": "Research Author & Frontend Dev",
                "institution": "Narasaraopeta Engineering College",
                "password": "admin123"
            },
            {
                "username": "mounika_m",
                "name": "M. Mounika",
                "role": "Lead Research Author",
                "institution": "Narasaraopeta Engineering College",
                "password": "admin123"
            },
            {
                "username": "karthik_k",
                "name": "Karthik Kama",
                "role": "Research Author",
                "institution": "Narasaraopeta Engineering College",
                "password": "research123"
            }
        ]
    })

# -------------------------------------------------------------
# PATIENT DIAGNOSES HISTORY API
# -------------------------------------------------------------
@app.route("/api/history", methods=["GET"])
def get_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, patient_id, patient_name, age, gender, disease_type,
               prediction, prediction_label, confidence, risk_level,
               input_features, multi_model_results, feature_importance, clinical_notes, timestamp
        FROM diagnoses
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    records = []
    for r in rows:
        records.append({
            "id": r["id"],
            "patient_id": r["patient_id"],
            "patient_name": r["patient_name"],
            "age": r["age"],
            "gender": r["gender"],
            "disease_type": r["disease_type"],
            "prediction": r["prediction"],
            "prediction_label": r["prediction_label"],
            "confidence": r["confidence"],
            "risk_level": r["risk_level"],
            "input_features": json.loads(r["input_features"]) if r["input_features"] else {},
            "multi_model_results": json.loads(r["multi_model_results"]) if r["multi_model_results"] else {},
            "feature_importance": json.loads(r["feature_importance"]) if r["feature_importance"] else [],
            "clinical_notes": r["clinical_notes"],
            "timestamp": r["timestamp"]
        })
    return jsonify({"success": True, "records": records, "count": len(records)})

@app.route("/api/history/save", methods=["POST"])
def save_diagnosis():
    data = request.get_json() or {}
    patient_id = data.get("patient_id", f"PT-{datetime.now().strftime('%Y%m%d%H%M')}")
    patient_name = data.get("patient_name", "Anonymous Patient")
    age = data.get("age", 50)
    gender = data.get("gender", "Unspecified")
    disease_type = data.get("disease_type", "General")
    prediction = data.get("prediction", 0)
    prediction_label = data.get("prediction_label", "Screened")
    confidence = data.get("confidence", 95.0)
    risk_level = data.get("risk_level", "Moderate")
    input_features = json.dumps(data.get("input_features", {}))
    multi_model_results = json.dumps(data.get("multi_model_results", {}))
    feature_importance = json.dumps(data.get("feature_importance", []))
    clinical_notes = data.get("clinical_notes", "Automated RVFL Clinical Screening Record.")
    user_id = data.get("user_id", 1)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO diagnoses (
            user_id, patient_id, patient_name, age, gender, disease_type,
            prediction, prediction_label, confidence, risk_level,
            input_features, multi_model_results, feature_importance, clinical_notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, patient_id, patient_name, age, gender, disease_type,
        prediction, prediction_label, confidence, risk_level,
        input_features, multi_model_results, feature_importance, clinical_notes
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({"success": True, "message": "Diagnostic record archived successfully", "record_id": new_id})

@app.route("/api/history/<int:record_id>", methods=["DELETE"])
def delete_record(record_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM diagnoses WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": f"Record {record_id} deleted."})

@app.route("/api/stats", methods=["GET"])
def get_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM diagnoses")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as heart_count FROM diagnoses WHERE disease_type LIKE '%Heart%'")
    heart_count = cursor.fetchone()["heart_count"]

    cursor.execute("SELECT COUNT(*) as bladder_count FROM diagnoses WHERE disease_type LIKE '%Bladder%'")
    bladder_count = cursor.fetchone()["bladder_count"]

    cursor.execute("SELECT COUNT(*) as high_risk FROM diagnoses WHERE risk_level IN ('High', 'Critical')")
    high_risk = cursor.fetchone()["high_risk"]
    conn.close()

    return jsonify({
        "total_screenings": total,
        "heart_cases": heart_count,
        "bladder_cases": bladder_count,
        "high_risk_cases": high_risk,
        "rvfl_heart_benchmark": 98.54,
        "rvfl_bladder_benchmark": 86.54,
        "avg_inference_latency_ms": 13.8
    })

@app.route("/api/chat", methods=["POST"])
def chat_assistant():
    """Context-aware RVFL research & diagnostic assistant endpoint."""
    data = request.get_json() or {}
    message = data.get("message", "")
    context = data.get("context", {})
    result = generate_chat_reply(message, context)
    return jsonify({"success": True, **result})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"==========================================================")
    print(f"  CardioBladd-RVFL Clinical Diagnostic System API Server  ")
    print(f"  Research by M. Mounika, Pavani Ravulapalli, et al.      ")
    print(f"  Running on: http://127.0.0.1:{port}                      ")
    print(f"==========================================================")
    app.run(host="0.0.0.0", port=port, debug=False)
