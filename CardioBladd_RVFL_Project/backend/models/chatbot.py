"""
RVFL Research & Clinical Assistant Chatbot Engine
Context-aware conversational assistant grounded in:
- Published Paper: 'Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis'
- Real-time patient diagnosis context & XAI biomarker explanations
- Live SQLite screening statistics & quick navigation actions
"""

from data.reference_ranges import (
    PAPER_METRICS,
    HEART_FEATURES_METADATA,
    BLADDER_FEATURES_METADATA
)
from database.db import get_connection


def _get_live_db_stats():
    try:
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
        return {
            "total": total,
            "heart": heart_count,
            "bladder": bladder_count,
            "high_risk": high_risk
        }
    except Exception:
        return {"total": 0, "heart": 0, "bladder": 0, "high_risk": 0}


def _find_biomarker_match(q):
    for f in HEART_FEATURES_METADATA:
        if f["id"].lower() in q or f["name"].lower() in q:
            return "Heart Disease", f
    for f in BLADDER_FEATURES_METADATA:
        if f["id"].lower() in q or f["name"].lower() in q:
            return "Bladder Cancer", f

    aliases = {
        "cholesterol": ("Heart Disease", "chol"),
        "blood pressure": ("Heart Disease", "trestbps"),
        "bp": ("Heart Disease", "trestbps"),
        "ecg": ("Heart Disease", "restecg"),
        "heart rate": ("Heart Disease", "thalach"),
        "angina": ("Heart Disease", "exang"),
        "st depression": ("Heart Disease", "oldpeak"),
        "chest pain": ("Heart Disease", "cp"),
        "fluoroscopy": ("Heart Disease", "ca"),
        "thallium": ("Heart Disease", "thal"),
        "hematuria": ("Bladder Cancer", "hematuria_rbc"),
        "blood in urine": ("Bladder Cancer", "hematuria_rbc"),
        "smoking": ("Bladder Cancer", "smoking_history"),
        "creatinine": ("Bladder Cancer", "serum_creatinine"),
        "urea": ("Bladder Cancer", "bun"),
        "alkaline": ("Bladder Cancer", "alkaline_phosphatase"),
        "alp": ("Bladder Cancer", "alkaline_phosphatase"),
        "epithelial": ("Bladder Cancer", "epithelial_cells"),
        "protein": ("Bladder Cancer", "urinary_protein"),
    }
    for alias, (disease, fid) in aliases.items():
        if alias in q:
            pool = HEART_FEATURES_METADATA if disease == "Heart Disease" else BLADDER_FEATURES_METADATA
            for f in pool:
                if f["id"] == fid:
                    return disease, f
    return None, None


def generate_chat_reply(message: str, context: dict = None) -> dict:
    """
    Processes a user message and optional UI/diagnosis context, returning:
      reply: str (markdown-formatted response)
      suggestions: list[str] (follow-up chips)
      action: dict | None (optional frontend navigation action)
    """
    msg = (message or "").strip()
    q = msg.lower()
    context = context or {}
    latest_diag = context.get("latest_diagnosis")

    if not msg:
        return {
            "reply": "Please type a question about the **RVFL model**, **Heart Disease / Bladder Cancer diagnosis**, **paper metrics**, or **clinical biomarkers**.",
            "suggestions": ["Explain RVFL model", "Compare model accuracies", "Who are the authors?"],
            "action": None
        }

    # 1. Greetings
    if q in {"hi", "hello", "hey", "hii", "hola", "good morning", "good afternoon", "good evening"}:
        return {
            "reply": (
                "Hello! I am the **CardioBladd-RVFL Assistant**.\n\n"
                "I can help you with:\n"
                "- **Interpreting your latest prediction** & XAI biomarker impact\n"
                "- **Paper benchmarks** (RVFL **98.54%** Heart / **86.54%** Bladder vs ELM, MLP, DNN, RNN)\n"
                "- **Clinical biomarker ranges** (Oldpeak, Cholesterol, Hematuria, Creatinine, etc.)\n"
                "- **Quick navigation** across the dashboard"
            ),
            "suggestions": [
                "Explain RVFL architecture",
                "Compare all 5 models",
                "Explain my last diagnosis",
                "Open Heart Prediction"
            ],
            "action": None
        }

    # 2. Navigation / Quick UI Actions
    if any(w in q for w in ["open ", "go to ", "navigate", "take me to", "launch "]):
        if "heart" in q:
            return {
                "reply": "Opening the **Heart Disease Diagnostic Studio** with all 13 Cleveland cardiovascular parameters ready.",
                "suggestions": ["What is Oldpeak?", "Explain Thallium test", "Compare Heart models"],
                "action": {"type": "switch_prediction", "disease": "heart"}
            }
        if "bladder" in q:
            return {
                "reply": "Opening the **Bladder Cancer Diagnostic Studio** with urinalysis and laboratory biomarkers.",
                "suggestions": ["Why is Hematuria important?", "Bladder dataset details"],
                "action": {"type": "switch_prediction", "disease": "bladder"}
            }
        if any(w in q for w in ["analytic", "dashboard", "chart", "roc", "confusion"]):
            return {
                "reply": "Switching to the **Analytics & Benchmarks Dashboard** showing Table II comparisons, ROC curves, and Confusion Matrices.",
                "suggestions": ["What is the Heart AUC?", "Explain the confusion matrix"],
                "action": {"type": "switch_tab", "tab": "dashboard"}
            }
        if any(w in q for w in ["record", "history", "patient", "emr", "saved"]):
            return {
                "reply": "Opening the **Patient Records** view backed by SQLite.",
                "suggestions": ["How many screenings are saved?", "Open Heart Prediction"],
                "action": {"type": "switch_tab", "tab": "history"}
            }
        if any(w in q for w in ["about", "paper", "author", "abstract", "equation"]):
            return {
                "reply": "Opening the **Research Paper & Methodology** view with authors, abstract, equations, and BibTeX citation.",
                "suggestions": ["Summarize the paper abstract", "Explain RVFL model"],
                "action": {"type": "switch_tab", "tab": "about"}
            }

    # 3. Context-Aware Current Diagnosis Interpretation
    if any(w in q for w in ["last diagnosis", "current diagnosis", "my result", "this patient", "why high risk", "why low risk", "explain result", "explain diagnosis", "next step", "recommendation"]):
        if latest_diag:
            disease = latest_diag.get("disease", "Clinical Screening")
            label = latest_diag.get("prediction_label", "Screened")
            risk_lvl = latest_diag.get("risk_level", "Moderate")
            risk_pct = latest_diag.get("risk_percentage", 0)
            conf = latest_diag.get("confidence", 0)
            top_feats = latest_diag.get("top_features", [])[:3]
            rec = latest_diag.get("clinical_recommendation", {})

            feat_lines = "\n".join(
                f"- **{f['label']}** (value `{f['value']}`): `{f['impact_percentage']:+.1f}%` ({f['direction']})"
                for f in top_feats
            )
            actions_list = rec.get("actions", [])
            action_lines = "\n".join(f"- {a}" for a in actions_list[:3])

            return {
                "reply": (
                    f"### Current {disease} Analysis\n"
                    f"- **Finding:** {label}\n"
                    f"- **Risk Level:** **{risk_lvl}** (`{risk_pct}%` probability) | **RVFL Confidence:** `{conf}%`\n\n"
                    f"**Top XAI Biomarker Drivers:**\n{feat_lines}\n\n"
                    f"**Recommended Actions ({rec.get('urgency', 'Standard')}):**\n{action_lines}"
                ),
                "suggestions": ["Compare model accuracies", "Open Analytics Dashboard", "Open Bladder Prediction"],
                "action": None
            }
        return {
            "reply": (
                "No prediction has been run in this session yet. Go to **CDSS Studio**, load one of the 1-click demo patient cases (or enter lab values), and click **Run RVFL Diagnostic Analysis**—then ask me to explain the result!"
            ),
            "suggestions": ["Open Heart Prediction", "Open Bladder Prediction"],
            "action": None
        }

    # 4. Specific Biomarker Inquiry
    disease_match, feat = _find_biomarker_match(q)
    if feat and any(w in q for w in ["what", "explain", "mean", "range", "normal", "unit", "tell", "about", "how", "why", feat["id"].lower(), feat["name"].lower()]):
        unit_str = f" ({feat['unit']})" if feat.get("unit") else ""
        normal_str = feat.get("normal_range", "See clinical options")
        return {
            "reply": (
                f"### {feat['name']}{unit_str} — *{disease_match}*\n"
                f"- **Clinical Meaning:** {feat.get('desc', 'Clinical laboratory parameter.')}\n"
                f"- **Reference / Normal Range:** `{normal_str}`\n"
                f"- **Default Studio Value:** `{feat.get('default')}`"
            ),
            "suggestions": ["Explain RVFL model", "Open Heart Prediction", "Open Bladder Prediction"],
            "action": None
        }

    # 5. Authors & Paper Info
    if any(w in q for w in ["author", "who wrote", "who made", "pavani", "mounika", "karthik", "sireesha", "college", "affiliation", "citation", "bibtex"]):
        authors_md = "\n".join(
            f"- **{a['name']}** — *{a['role']}* ({a['dept']})"
            for a in PAPER_METRICS["authors"]
        )
        return {
            "reply": (
                f"### Research Paper Authors\n"
                f"**Title:** *{PAPER_METRICS['title']}*\n\n"
                f"{authors_md}"
            ),
            "suggestions": ["Summarize abstract", "Compare model accuracies", "Open Research Paper"],
            "action": None
        }

    # 6. Abstract / Paper Summary
    if any(w in q for w in ["abstract", "summary", "paper about", "objective", "goal"]):
        return {
            "reply": f"### Paper Summary\n{PAPER_METRICS['abstract']}",
            "suggestions": ["Explain RVFL model", "Show dataset sizes", "Compare model accuracies"],
            "action": None
        }

    # 7. RVFL Architecture & Mathematical Equations
    if any(w in q for w in ["rvfl", "how does", "architecture", "skip connection", "equation", "math", "ridge", "formula", "closed-form", "closed form", "why rvfl", "advantage"]):
        return {
            "reply": (
                "### How Random Vector Functional Link (RVFL) Works\n"
                "Unlike DNN/RNN models that rely on slow iterative backpropagation, **RVFL** uses:\n"
                "1. **Randomized Hidden Layer:** `H = g(X · W + b)` with fixed random weights and ReLU/Tanh activations.\n"
                "2. **Direct Input-to-Output Skip Connections + Polynomials:** Concatenates raw inputs `X` directly with hidden features: `Z = [X, H, H²]`.\n"
                "3. **Closed-Form Ridge Solution (Eq. 6):** Solves output weights analytically in one step:\n"
                "   `β = (ZᵀZ + λI)⁻¹ ZᵀY`\n\n"
                "**Result:** Sub-15 ms inference, high generalization on small clinical datasets, and **98.54%** Heart / **86.54%** Bladder accuracy."
            ),
            "suggestions": ["Compare model accuracies", "What is the ROC AUC?", "Open Analytics"],
            "action": None
        }

    # 8. Model Comparison & Accuracies
    if any(w in q for w in ["accuracy", "accuracies", "compare", "benchmark", "table", "elm", "dnn", "rnn", "mlp", "best model", "performance"]):
        rows = "\n".join(
            f"- **{m['model']}**: Heart `{m['heart_acc']}%` | Bladder `{m['bladder_acc']}%` | Speed `{m['speed']}`"
            for m in PAPER_METRICS["model_accuracies"]
        )
        return {
            "reply": (
                f"### Benchmark Accuracy Comparison (Paper Table II)\n"
                f"{rows}\n\n"
                f"**RVFL** outperforms ELM, MLP, DNN, and RNN on both clinical datasets."
            ),
            "suggestions": ["Explain RVFL architecture", "What is the ROC AUC?", "Open Analytics"],
            "action": None
        }

    # 9. ROC, AUC & Confusion Matrix
    if any(w in q for w in ["roc", "auc", "confusion", "matrix", "false positive", "false negative", "precision", "recall"]):
        return {
            "reply": (
                "### ROC-AUC & Confusion Matrix Results (Paper Figs. 2–5)\n"
                "- **Heart Disease RVFL:** Accuracy `98.54%`, **ROC AUC = `0.94`** | Confusion Matrix: `TN=59, FP=3, FN=0, TP=143` (100% recall on positive cases).\n"
                "- **Bladder Cancer RVFL:** Accuracy `86.54%`, **Macro-AUC = `0.35`** | Confusion Matrix: `TN=213, FP=16, FN=19, TP=12`."
            ),
            "suggestions": ["Open Analytics Dashboard", "Show dataset details"],
            "action": None
        }

    # 10. Datasets & Preprocessing
    if any(w in q for w in ["dataset", "data", "samples", "smote", "preprocess", "imputation", "selectkbest", "features", "cleveland"]):
        return {
            "reply": (
                "### Clinical Datasets & Preprocessing Pipeline\n"
                "- **Heart Disease (Cleveland):** `303` patient cases, `13` clinical variables (`80:20` train-test split, z-score standardization).\n"
                "- **Bladder Cancer Lab Dataset:** `1,336` patient records, `40` informative features selected via `SelectKBest (mutual_info_classif)` + **SMOTETomek** class balancing on training split.\n"
                "- **Preprocessing (Eq. 1–2):** Mean imputation for missing values and standard scaling `x' = (x - μ) / σ`."
            ),
            "suggestions": ["What is Oldpeak?", "Why is Hematuria important?", "Compare model accuracies"],
            "action": None
        }

    # 11. Live Database / Screening Stats
    if any(w in q for w in ["how many", "saved", "database", "count", "stats", "records", "screenings"]):
        stats = _get_live_db_stats()
        return {
            "reply": (
                f"### Live System Screening Database\n"
                f"- **Archived Patient Records:** `{stats['total']}` total\n"
                f"- **Heart Disease Screenings:** `{stats['heart']}`\n"
                f"- **Bladder Cancer Screenings:** `{stats['bladder']}`\n"
                f"- **High / Critical Risk Flagged:** `{stats['high_risk']}`"
            ),
            "suggestions": ["Open Patient Records", "Open Heart Prediction"],
            "action": None
        }

    # 12. Login / Signup / Help
    if any(w in q for w in ["login", "signup", "sign up", "account", "password", "help", "how to use"]):
        return {
            "reply": (
                "### How to Use CardioBladd-RVFL\n"
                "1. **Login / Sign Up:** Use the top-right **Login** / **Sign Up** buttons (1-click author accounts available).\n"
                "2. **Run Prediction:** Open **CDSS Studio**, pick **Heart Disease** or **Bladder Cancer**, load a demo preset or enter lab values, and click **Run RVFL Diagnostic Analysis**.\n"
                "3. **Save & Export:** Save evaluations to SQLite **Patient Records** or print a clean diagnostic report.\n"
                "4. **Explore Benchmarks:** Check **Analytics** for Table II charts, ROC curves, and Confusion Matrices."
            ),
            "suggestions": ["Open Heart Prediction", "Open Analytics", "Compare model accuracies"],
            "action": None
        }

    # Default smart fallback
    return {
        "reply": (
            f"I received your question: *\"{msg}\"*. Here are the areas I know in detail:\n"
            "- **RVFL Model & Math** (skip connections, polynomial expansion, ridge closed-form solution)\n"
            "- **Paper Benchmarks** (**98.54%** Heart, **86.54%** Bladder, AUC, Confusion Matrices)\n"
            "- **Biomarker Reference Ranges** (e.g., *Oldpeak*, *Cholesterol*, *Hematuria*, *Creatinine*)\n"
            "- **Your Latest Diagnosis** (ask *\"Explain my last diagnosis\"*)"
        ),
        "suggestions": ["Explain RVFL model", "Compare model accuracies", "Explain my last diagnosis"],
        "action": None
    }
