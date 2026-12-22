# CardioBladd-RVFL: Explainable Clinical Decision Support System

> **A Full-Stack Medical Diagnostic Web Application based on the Research Paper:**  
> **"Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis"**  
> *Authors:* **M. Mounika, Pavani Ravulapalli, Karthik Kama, Pavani Merugu, V. Keerthii, Dr. Sireesha Moturi, B. Jyothi**  
> *Affiliations:*  
> - Department of Computer Science & Engineering, **Narasaraopeta Engineering College (Autonomous)**, Narasaraopet, Palnadu District, Andhra Pradesh, India  
> - Department of CSD, **Vardhaman College of Engineering**, Shamshabad, Hyderabad  
> - Department of Computer Science & Engineering, **GRIET**, Bachupally, Hyderabad, Telangana, India  

---

## 📌 Executive Summary & Key Results

| Disease Domain | Validated Patients | Selected Features | Proposed RVFL Accuracy | Competitor Comparison (DNN / RNN / MLP / ELM) |
| :--- | :---: | :---: | :---: | :---: |
| **Cardiovascular (Heart Disease)** | 303 cases | 13 Cleveland clinical features | **98.54%** | RVFL (98.54%) > ELM (95.21%) > MLP (93.17%) > DNN (79.51%) > RNN (69.76%) |
| **Urological Oncology (Bladder Cancer)** | 1,336 records | 40 lab & urinalysis features | **86.54%** | RVFL (86.54%) > ELM (81.23%) > DNN (80.00%) > MLP (78.46%) > RNN (70.38%) |

---

## 🔬 Scientific Highlights & RVFL Mathematical Model

The application implements the **Random Vector Functional Link (RVFL)** neural network characterized by:
1. **Random Hidden Projections ($W \sim \mathcal{N}(0, 1)$):** Hidden layer weights and biases are generated randomly and remain fixed, completely removing iterative backpropagation.
2. **Direct Input-to-Output Skip Connections ($Z = [X, H_{poly}]$):** Enables the network to model linear trends directly while capturing complex nonlinearities through $H$.
3. **Polynomial Feature Augmentation ($H_{poly} = [H, H^2]$):** Degree-2 polynomial expansions elevate classification capacity.
4. **Regularized Closed-Form Output ($\beta = (Z^T Z + \lambda I)^{-1} Z^T Y$):** Solves weights in a single algebraic step with sub-15ms inference latency.

---

## 💻 Tech Stack

- **Backend:** Python 3.14 / 3.10+, Flask, Flask-CORS, NumPy, Scikit-Learn, Pandas, SQLite3
- **Frontend:** HTML5, CSS3 (Modern Glassmorphic Clinical UI, Custom CSS Variables, Print Media Styles), Vanilla JavaScript (Modular ES6+), Chart.js (Interactive Charts)
- **Database:** SQLite (`backend/database/medico.db`) storing user accounts and archived patient diagnostic evaluations.

---

## 🚀 Quick Start Guide

### Option 1: Double-Click Startup (Windows)
Double-click `start.bat` in the root folder. It will launch the Flask server and open the dashboard in your default browser.

### Option 2: Command Line Startup
```bash
# 1. Navigate to the project root:
cd c:\Users\pavan\OneDrive\Desktop\medico_diagnosys

# 2. Run the application:
python run.py
```
Then open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🌟 Application Features & Walkthrough

### 1. 🏠 Home Page
- **Hero Section:** Research overview, IEEE/Springer publication badge, and direct call-to-actions.
- **Live Clinical Metrics Strip:** Real-time counters showing 98.54% Heart Accuracy, 86.54% Bladder Accuracy, and 1,639+ validated records.
- **Dual Disease Diagnostic Cards:** Instant launchers for Heart Disease and Bladder Cancer studios.
- **Methodology Flowchart (Figure 1):** Step-by-step interactive visual representation of Data Ingestion $\rightarrow$ Imputation $\rightarrow$ Randomized Projection $\rightarrow$ Closed-form Output $\rightarrow$ CDSS Deployment.

### 2. 🔬 CDSS Prediction Studio
- **Disease Switcher:** Toggle smoothly between **Heart Disease (Cardiovascular)** and **Bladder Cancer (Oncology)**.
- **Patient Information Bar:** Input patient name, ID, and exam date.
- **One-Click Preset Patient Loaders:**
  - ⚡ *Healthy Case (e.g. 42yo Female, normal vitals)*
  - ⚡ *Borderline Case (e.g. 53yo Male, stage 1 HTN, flat ST)*
  - ⚡ *High-Risk Case (e.g. 67yo Male, 3.4mm downsloping ST depression, triple vessel occlusion)*
- **Dynamic Biomarker Inputs:** Form fields display clinical units, normal medical ranges, and tooltips.
- **Instant Diagnostic Findings:**
  - Disease outcome banner with color-coded risk tier (Low, Moderate, Elevated, Critical).
  - Circular SVG Confidence Meter (e.g. 98.5% confidence).
  - **Multi-Model Consensus Matrix:** Compares predictions and confidences of RVFL (Proposed) vs ELM, MLP, DNN, and RNN side-by-side.
  - **Explainable AI (XAI) Biomarker Impact:** Directional horizontal impact bars highlighting risk drivers vs protective factors.
  - **Physician Action Plan:** Clinical recommendations based on assessed risk tier.
  - **Hospital-Grade Printable Report:** Generates a clean printable medical evaluation sheet with clinician signature lines.
  - **Save to Database:** Saves the record to SQLite for historical tracking.

### 3. 📊 Analytics Dashboard
- Live screening KPIs and case counts.
- **Benchmark Bar Chart (Table II from paper):** Visual comparison of all 5 models on both datasets.
- **Interactive ROC Curves:** Toggle between Heart RVFL (AUC = 0.94) and Bladder RVFL (Macro-AUC = 0.35).
- **Confusion Matrix Viewer (Figures 4 & 5 from paper):** Interactive 2x2 grids showing TP, TN, FP, FN with calculated precision and recall.
- **Architectural Radar Chart:** Compares RVFL vs Deep Neural Networks across Generalization, Speed, and Small-Data Robustness.

### 4. 📁 Patient Records (Database History)
- Filterable and searchable electronic medical records (EMR) stored in SQLite.
- Displays Patient ID, Name, Demographics, Disease Domain, Risk Classification, RVFL Confidence, and Timestamp.
- 1-click delete or re-examination actions.

### 5. 📜 Research Paper & Author Section
- Complete paper metadata, title, abstract, and author contacts:
  - **M. Mounika** (`medurimounika05@gmail.com`)
  - **Pavani Ravulapalli** (`pavaniravulapalli2005@gmail.com`)
  - **Karthik Kama** (`kamakarthik98@gmail.com`)
  - **Pavani Merugu** (`mpavani734@gmail.com`)
  - **V. Keerthii** (`keerthiv@griet.ac.in`)
  - **Dr. Sireesha Moturi** (`sireeshamoturi@gmail.com`)
  - **B. Jyothi** (`jyothi.jay16@gmail.com`)
- Mathematical formulation display (Equations 1 through 7 with LaTeX-style rendering).
- 1-click BibTeX citation copy box.

### 6. 🔐 Research Author Authentication & Roles
- Modal supporting **Sign In** and **New Account Registration**.
- Role assignment: *Research Author, Student Researcher, ML / Frontend Developer, Faculty Guide, Medical Reviewer*.
- One-click demo logins for paper authors (**Pavani Ravulapalli**, **M. Mounika**, **Karthik Kama**) with instant session persistence.

---

## 🌐 REST API Endpoints Reference

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/api/health` | `GET` | System health check and model status |
| `/api/paper/metrics` | `GET` | Exact benchmark tables and paper metadata |
| `/api/metadata/features` | `GET` | Input schema, units, and normal ranges |
| `/api/presets/<disease>` | `GET` | Preset patient test cases (`heart` or `bladder`) |
| `/api/predict/heart` | `POST` | Cardiovascular RVFL diagnosis + multi-model consensus + XAI |
| `/api/predict/bladder` | `POST` | Bladder Cancer RVFL diagnosis + multi-model consensus + XAI |
| `/api/auth/login` | `POST` | Authenticate clinician and return JWT token |
| `/api/auth/signup` | `POST` | Register new clinician profile |
| `/api/history` | `GET` | Retrieve list of saved patient diagnoses |
| `/api/history/save` | `POST` | Archive a diagnostic evaluation to SQLite database |
| `/api/history/<id>` | `DELETE` | Delete record by ID |
| `/api/stats` | `GET` | Live dashboard counters and case statistics |
| `/` | `GET` | Serves the full-stack web frontend |
