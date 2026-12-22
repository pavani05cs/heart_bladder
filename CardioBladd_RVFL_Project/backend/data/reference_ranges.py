"""
Clinical reference ranges, feature definitions, and paper benchmark constants.
Directly aligns with the published paper:
'Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis'
"""

PAPER_METRICS = {
    "title": "Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis",
    "authors": [
        {"name": "M. Mounika", "role": "Lead Author", "email": "medurimounika05@gmail.com", "dept": "Dept. of CSE, Narasaraopeta Engineering College"},
        {"name": "Pavani Ravulapalli", "role": "Co-Author & Researcher", "email": "pavaniravulapalli2005@gmail.com", "dept": "Dept. of CSE, Narasaraopeta Engineering College"},
        {"name": "Karthik Kama", "role": "Author", "email": "kamakarthik98@gmail.com", "dept": "Dept. of CSE, Narasaraopeta Engineering College"},
        {"name": "Pavani Merugu", "role": "Author", "email": "mpavani734@gmail.com", "dept": "Dept. of CSD, Vardhaman College of Engineering"},
        {"name": "V. Keerthii", "role": "Author", "email": "keerthiv@griet.ac.in", "dept": "Dept. of CSE, GRIET, Hyderabad"},
        {"name": "Dr. Sireesha Moturi", "role": "Faculty Guide", "email": "sireeshamoturi@gmail.com", "dept": "Dept. of CSE, Narasaraopeta Engineering College"},
        {"name": "B. Jyothi", "role": "Author", "email": "jyothi.jay16@gmail.com", "dept": "Dept. of CSE, Narasaraopeta Engineering College"}
    ],
    "abstract": "Diagnosis of the disease correctly and effectively is a primary consideration in the prevailing healthcare system especially in cases of emergency and urgent conditions. In the current paper, a proposed scheme is introduced based on the Random Vector Functional Links (RVFL) machine learning model when diagnosing two diseases: bladder cancer and heart disease, on the basis of available clinical laboratory and patient information. The proposed methodology leverages RVFL due to its fast training and excellent generalization achieved through randomized hidden representations and direct input-to-output skip connections. As observed, the proposed RVFL model achieves 86.54% accuracy on bladder cancer and 98.54% on heart disease diagnosis.",
    "model_accuracies": [
        {"model": "RVFL (Proposed)", "bladder_acc": 86.54, "heart_acc": 98.54, "speed": "< 15 ms", "training_style": "Closed-Form Pseudoinverse", "status": "Best Performing"},
        {"model": "ELM",             "bladder_acc": 81.23, "heart_acc": 95.21, "speed": "< 25 ms", "training_style": "Randomized (No Skip)",    "status": "Competitive"},
        {"model": "MLP",             "bladder_acc": 78.46, "heart_acc": 93.17, "speed": "180 ms",  "training_style": "Iterative Backprop",      "status": "Moderate"},
        {"model": "DNN",             "bladder_acc": 80.00, "heart_acc": 79.51, "speed": "420 ms",  "training_style": "Deep Hierarchical",       "status": "Overfitting Risk"},
        {"model": "RNN (LSTM/SRNN)", "bladder_acc": 70.38, "heart_acc": 69.76, "speed": "650 ms",  "training_style": "Sequential Unrolling",    "status": "Weak for Tabular"}
    ],
    "datasets": {
        "heart": {
            "name": "Heart Disease Clinical Dataset (Cleveland)",
            "samples": 303,
            "features": 13,
            "rvfl_acc": 98.54,
            "auc": 0.94,
            "description": "Standardized cardiovascular clinical variables including electrocardiographic parameters, resting vitals, and fluoroscopy markers."
        },
        "bladder": {
            "name": "Bladder Cancer Clinical Laboratory Dataset",
            "samples": 1336,
            "features": 40, # 40 features selected via SelectKBest mutual info
            "rvfl_acc": 86.54,
            "auc": 0.35, # Macro-AUC as reported in Figure 3
            "description": "Biochemical blood tests, urinalysis indicators, microscopic sediment evaluation, and patient lifestyle/demographic exposure data."
        }
    },
    "roc_curves": {
        "heart": {
            "auc": 0.94,
            "points": [
                [0.0, 0.0], [0.0, 0.09], [0.04, 0.09], [0.04, 0.98],
                [0.10, 0.98], [0.25, 0.98], [0.50, 0.98], [0.79, 0.98],
                [0.79, 1.0], [1.0, 1.0]
            ]
        },
        "bladder": {
            "auc": 0.35,
            "points": [
                [0.0, 0.0], [0.08, 0.03], [0.15, 0.12], [0.27, 0.23],
                [0.39, 0.26], [0.40, 0.29], [0.64, 0.42], [0.67, 0.46],
                [0.82, 0.49], [0.85, 0.55], [0.89, 0.65], [0.93, 0.67],
                [0.97, 0.71], [1.0, 1.0]
            ]
        }
    },
    "confusion_matrices": {
        "heart": {
            "title": "Heart - RVFL Confusion Matrix",
            "labels": ["Healthy (0)", "Disease (1)"],
            "matrix": [
                [59, 3],
                [0, 143]
            ],
            "total": 205,
            "accuracy": 98.54
        },
        "bladder": {
            "title": "Bladder - RVFL Confusion Matrix",
            "labels": ["Benign (0)", "Malignant (1)"],
            "matrix": [
                [213, 16],
                [19, 12]
            ],
            "total": 260,
            "accuracy": 86.54
        }
    }
}

HEART_FEATURES_METADATA = [
    {
        "id": "age",
        "name": "Age",
        "unit": "years",
        "type": "numeric",
        "min": 25,
        "max": 85,
        "step": 1,
        "default": 55,
        "normal_range": "25 - 60 years",
        "desc": "Patient chronological age in completed years."
    },
    {
        "id": "sex",
        "name": "Sex / Gender",
        "type": "select",
        "options": [
            {"value": 1, "label": "Male (Higher baseline CV risk)"},
            {"value": 0, "label": "Female"}
        ],
        "default": 1,
        "desc": "Biological sex at birth."
    },
    {
        "id": "cp",
        "name": "Chest Pain Type (CP)",
        "type": "select",
        "options": [
            {"value": 0, "label": "Typical Angina (Retrosternal exertional discomfort)"},
            {"value": 1, "label": "Atypical Angina (Pleural/positional symptoms)"},
            {"value": 2, "label": "Non-Anginal Pain (Musculoskeletal/GI etiology)"},
            {"value": 3, "label": "Asymptomatic (Silent ischemia / No overt pain)"}
        ],
        "default": 0,
        "desc": "Clinical classification of chest discomfort."
    },
    {
        "id": "trestbps",
        "name": "Resting Blood Pressure",
        "unit": "mm Hg",
        "type": "numeric",
        "min": 90,
        "max": 200,
        "step": 1,
        "default": 130,
        "normal_range": "< 120 mm Hg (Normal), 120-129 (Elevated)",
        "desc": "Resting blood pressure measured upon hospital admission."
    },
    {
        "id": "chol",
        "name": "Serum Cholesterol",
        "unit": "mg/dl",
        "type": "numeric",
        "min": 120,
        "max": 580,
        "step": 1,
        "default": 240,
        "normal_range": "< 200 mg/dl (Desirable), > 240 (High)",
        "desc": "Total fasting serum cholesterol level."
    },
    {
        "id": "fbs",
        "name": "Fasting Blood Sugar > 120 mg/dl",
        "type": "select",
        "options": [
            {"value": 0, "label": "No (Normal fasting glucose ≤ 120 mg/dl)"},
            {"value": 1, "label": "Yes (Hyperglycemia / Diabetic threshold > 120 mg/dl)"}
        ],
        "default": 0,
        "desc": "Fasting blood sugar state."
    },
    {
        "id": "restecg",
        "name": "Resting ECG Results",
        "type": "select",
        "options": [
            {"value": 0, "label": "Normal sinus rhythm"},
            {"value": 1, "label": "ST-T wave abnormality (T wave inversions / ST depression)"},
            {"value": 2, "label": "Definite/probable left ventricular hypertrophy (Estes criteria)"}
        ],
        "default": 1,
        "desc": "12-lead baseline electrocardiographic recording."
    },
    {
        "id": "thalach",
        "name": "Maximum Heart Rate Achieved",
        "unit": "bpm",
        "type": "numeric",
        "min": 70,
        "max": 210,
        "step": 1,
        "default": 150,
        "normal_range": "Target: 220 - Age (usually 140 - 180 bpm)",
        "desc": "Peak heart rate during graded exercise treadmill test."
    },
    {
        "id": "exang",
        "name": "Exercise Induced Angina",
        "type": "select",
        "options": [
            {"value": 0, "label": "No (No angina precipitated by exertion)"},
            {"value": 1, "label": "Yes (Chest pain triggered during exercise)"}
        ],
        "default": 0,
        "desc": "Presence of myocardial ischemia symptoms during exertion."
    },
    {
        "id": "oldpeak",
        "name": "ST Depression (Oldpeak)",
        "unit": "mm",
        "type": "numeric",
        "min": 0.0,
        "max": 6.5,
        "step": 0.1,
        "default": 1.2,
        "normal_range": "< 1.0 mm (Normal), ≥ 1.0 mm (Ischemia)",
        "desc": "ST segment depression induced by exercise relative to resting baseline."
    },
    {
        "id": "slope",
        "name": "Slope of Peak Exercise ST",
        "type": "select",
        "options": [
            {"value": 0, "label": "Upsloping (Physiologically benign)"},
            {"value": 1, "label": "Flat (Equivocal / Borderline ischemic)"},
            {"value": 2, "label": "Downsloping (High probability of severe CAD)"}
        ],
        "default": 1,
        "desc": "Morphological orientation of the ST segment at peak exercise."
    },
    {
        "id": "ca",
        "name": "Major Vessels Colored by Fluoroscopy",
        "type": "select",
        "options": [
            {"value": 0, "label": "0 vessels (Clear coronaries)"},
            {"value": 1, "label": "1 major vessel occluded/stenotic"},
            {"value": 2, "label": "2 major vessels occluded/stenotic"},
            {"value": 3, "label": "3 major vessels occluded/stenotic (Triple vessel disease)"}
        ],
        "default": 0,
        "desc": "Number of major coronary arteries with >50% luminal narrowing under fluoroscopy."
    },
    {
        "id": "thal",
        "name": "Thallium Stress Scintigraphy",
        "type": "select",
        "options": [
            {"value": 1, "label": "Normal perfusion (No myocardial defect)"},
            {"value": 2, "label": "Fixed defect (Old infarction / Non-viable tissue)"},
            {"value": 3, "label": "Reversible defect (Active stress-induced ischemia)"}
        ],
        "default": 2,
        "desc": "Nuclear stress myocardial perfusion imaging defect status."
    }
]

BLADDER_FEATURES_METADATA = [
    {
        "id": "age",
        "name": "Patient Age",
        "unit": "years",
        "type": "numeric",
        "min": 20,
        "max": 90,
        "step": 1,
        "default": 63,
        "normal_range": "Peak incidence > 60 years",
        "desc": "Patient age in years."
    },
    {
        "id": "gender",
        "name": "Gender",
        "type": "select",
        "options": [
            {"value": 1, "label": "Male (3-4x elevated epidemiological incidence)"},
            {"value": 0, "label": "Female"}
        ],
        "default": 1,
        "desc": "Biological sex."
    },
    {
        "id": "smoking_history",
        "name": "Tobacco / Smoking Exposure",
        "type": "select",
        "options": [
            {"value": 0, "label": "Non-Smoker (No exposure)"},
            {"value": 1, "label": "Former Smoker (< 15 pack-years)"},
            {"value": 2, "label": "Current Smoker / Heavy Exposure (> 15 pack-years)"}
        ],
        "default": 1,
        "desc": "Aromatic amines and nitrosamines from tobacco are leading carcinogens for urothelial cancer."
    },
    {
        "id": "hematuria_rbc",
        "name": "Urinary Hematuria (RBC count)",
        "type": "select",
        "options": [
            {"value": 0, "label": "Normal (< 3 RBC / High-Power Field)"},
            {"value": 1, "label": "Microscopic Hematuria (3 - 10 RBC / HPF)"},
            {"value": 2, "label": "Gross / Frank Hematuria (> 10 RBC / HPF, Visible blood)"}
        ],
        "default": 1,
        "desc": "Painless microscopic or gross hematuria is the hallmark primary clinical presentation of bladder cancer in 85% of cases."
    },
    {
        "id": "wbc_count",
        "name": "Urine Leukocytes (WBC / HPF)",
        "unit": "/HPF",
        "type": "numeric",
        "min": 0,
        "max": 50,
        "step": 1,
        "default": 5,
        "normal_range": "0 - 5 /HPF (Normal)",
        "desc": "Leukocyte count in centrifuged urine sediment."
    },
    {
        "id": "urinary_protein",
        "name": "Urinary Protein (Dipstick)",
        "type": "select",
        "options": [
            {"value": 0, "label": "Negative (< 10 mg/dL)"},
            {"value": 1, "label": "Trace (10 - 20 mg/dL)"},
            {"value": 2, "label": "Positive 1+ (30 mg/dL)"},
            {"value": 3, "label": "High 2+ / 3+ (> 100 mg/dL)"}
        ],
        "default": 1,
        "desc": "Proteinuria presence indicating mucosal barrier compromise or glomerular leakage."
    },
    {
        "id": "specific_gravity",
        "name": "Urine Specific Gravity",
        "unit": "ratio",
        "type": "numeric",
        "min": 1.002,
        "max": 1.040,
        "step": 0.001,
        "default": 1.020,
        "normal_range": "1.005 - 1.030",
        "desc": "Urine concentration and osmolality index."
    },
    {
        "id": "serum_creatinine",
        "name": "Serum Creatinine",
        "unit": "mg/dL",
        "type": "numeric",
        "min": 0.4,
        "max": 5.0,
        "step": 0.1,
        "default": 1.1,
        "normal_range": "0.7 - 1.3 mg/dL",
        "desc": "Renal filtration marker. Elevated in urinary tract obstruction."
    },
    {
        "id": "bun",
        "name": "Blood Urea Nitrogen (BUN)",
        "unit": "mg/dL",
        "type": "numeric",
        "min": 5.0,
        "max": 60.0,
        "step": 0.5,
        "default": 18.0,
        "normal_range": "7 - 20 mg/dL",
        "desc": "Serum blood urea nitrogen level."
    },
    {
        "id": "alkaline_phosphatase",
        "name": "Alkaline Phosphatase (ALP)",
        "unit": "U/L",
        "type": "numeric",
        "min": 30,
        "max": 400,
        "step": 1,
        "default": 95,
        "normal_range": "44 - 147 U/L",
        "desc": "Serum enzyme elevated in bone metastases or advanced hepatobiliary involvement."
    },
    {
        "id": "epithelial_cells",
        "name": "Urine Microscopic Epithelial Cells",
        "type": "select",
        "options": [
            {"value": 0, "label": "Few squamous / transitional cells (< 5 /HPF)"},
            {"value": 1, "label": "Moderate urothelial clustering (5 - 15 /HPF)"},
            {"value": 2, "label": "Marked shedding / Atypical urothelial cytology"}
        ],
        "default": 1,
        "desc": "Urothelial cellular dyskaryosis and shedding under microscopic phase contrast."
    },
    {
        "id": "family_history",
        "name": "Family History of Bladder/Urothelial Cancer",
        "type": "select",
        "options": [
            {"value": 0, "label": "No known first-degree family history"},
            {"value": 1, "label": "Positive first-degree relative with bladder/renal cancer"}
        ],
        "default": 0,
        "desc": "Genetic predisposition and shared environmental carcinogen history."
    }
]

PRESET_CASES = {
    "heart": [
        {
            "id": "heart_healthy",
            "name": "Case 1: Low-Risk / Healthy Female (42y)",
            "badge": "Healthy / Low Risk",
            "badge_color": "emerald",
            "values": {
                "age": 42,
                "sex": 0,
                "cp": 2,
                "trestbps": 115,
                "chol": 182,
                "fbs": 0,
                "restecg": 0,
                "thalach": 174,
                "exang": 0,
                "oldpeak": 0.2,
                "slope": 0,
                "ca": 0,
                "thal": 1
            },
            "summary": "Younger female with non-anginal discomfort, normal ECG, excellent exercise tolerance, and clear coronary vessels."
        },
        {
            "id": "heart_borderline",
            "name": "Case 2: Borderline / Intermediate Male (53y)",
            "badge": "Moderate Risk",
            "badge_color": "amber",
            "values": {
                "age": 53,
                "sex": 1,
                "cp": 1,
                "trestbps": 138,
                "chol": 248,
                "fbs": 0,
                "restecg": 1,
                "thalach": 142,
                "exang": 0,
                "oldpeak": 1.2,
                "slope": 1,
                "ca": 1,
                "thal": 2
            },
            "summary": "Middle-aged male with stage 1 hypertension, borderline hypercholesterolemia, single vessel calcification, and flat exercise ST slope."
        },
        {
            "id": "heart_high_risk",
            "name": "Case 3: Critical Severe CAD Patient (67y)",
            "badge": "High Risk / Acute",
            "badge_color": "rose",
            "values": {
                "age": 67,
                "sex": 1,
                "cp": 0,
                "trestbps": 164,
                "chol": 312,
                "fbs": 1,
                "restecg": 2,
                "thalach": 118,
                "exang": 1,
                "oldpeak": 3.4,
                "slope": 2,
                "ca": 2,
                "thal": 3
            },
            "summary": "Elderly male exhibiting classic typical angina, severe exertional ST depression (3.4mm downsloping), dual vessel fluoroscopic occlusion, and reversible thallium ischemia."
        }
    ],
    "bladder": [
        {
            "id": "bladder_benign",
            "name": "Case 1: Benign / Micro-Hematuria Post-Exercise (34y)",
            "badge": "Benign / Low Risk",
            "badge_color": "emerald",
            "values": {
                "age": 34,
                "gender": 1,
                "smoking_history": 0,
                "hematuria_rbc": 1,
                "wbc_count": 2,
                "urinary_protein": 0,
                "specific_gravity": 1.022,
                "serum_creatinine": 0.9,
                "bun": 14.0,
                "alkaline_phosphatase": 74,
                "epithelial_cells": 0,
                "family_history": 0
            },
            "summary": "Young athletic male with transient trace microhematuria following intense endurance training. No smoking exposure, normal renal parameters."
        },
        {
            "id": "bladder_borderline",
            "name": "Case 2: Borderline / Chronic Smoker with Dysuria (56y)",
            "badge": "Borderline / Watchful",
            "badge_color": "amber",
            "values": {
                "age": 56,
                "gender": 1,
                "smoking_history": 1,
                "hematuria_rbc": 1,
                "wbc_count": 7,
                "urinary_protein": 1,
                "specific_gravity": 1.018,
                "serum_creatinine": 1.2,
                "bun": 19.5,
                "alkaline_phosphatase": 110,
                "epithelial_cells": 1,
                "family_history": 0
            },
            "summary": "56-year-old former smoker presenting with mild microscopic hematuria and moderate urothelial exfoliation. Warranting urine NMP22 and follow-up cystoscopy."
        },
        {
            "id": "bladder_malignant",
            "name": "Case 3: High-Risk Suspected Urothelial Carcinoma (71y)",
            "badge": "Malignant / Urgent",
            "badge_color": "rose",
            "values": {
                "age": 71,
                "gender": 1,
                "smoking_history": 2,
                "hematuria_rbc": 2,
                "wbc_count": 18,
                "urinary_protein": 2,
                "specific_gravity": 1.015,
                "serum_creatinine": 1.6,
                "bun": 28.0,
                "alkaline_phosphatase": 185,
                "epithelial_cells": 2,
                "family_history": 1
            },
            "summary": "71-year-old heavy lifelong smoker with painless gross hematuria, markedly atypical urothelial cytology, elevated ALP, and positive family history."
        }
    ]
}
