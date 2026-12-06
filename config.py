"""
Central settings for the MATRI app.

Change names, lines on the header, model files and referral thresholds here.
Every clinical threshold is left as None until it is agreed with
Prof. Mandal / a clinician. While a threshold is None the app shows the
measurement but gives no colour for it.
"""

# ---------------------------------------------------------------- branding --
APP_NAME = "MATRI"
APP_FULL_NAME = "Mobile AI Triage for Rural India"
APP_TAGLINE = "Pregnancy screening support for village health workers"
SUPERVISION_LINE = (
    "Under the supervision of Prof. Subhamoy Mandal, "
    "School of Medical Science and Technology, IIT Kharagpur"
)
DEVELOPER_LINE = (
    "Developed by Nippon Biswas, M.Tech (CSDP), Department of Mathematics, "
    "IIT Kharagpur"
)

# Put the two logo files in assets/ (copy them from your dvs-sperm repo).
# Missing files are skipped without an error.
LOGO_FILES = [
    "assets/iitkgp_logo.png",
    "assets/iitkgp_platinum_jubilee_logo.png",
]

DISCLAIMER = (
    "Screening aid only, not a diagnosis. Results must be confirmed by a "
    "doctor. This app never determines or shows the sex of the baby "
    "(PCPNDT Act). No image or patient data is saved on the server."
)

# ------------------------------------------------------ look of the app --
TAGLINE_BAND = "SPOT DANGER EARLY · SAFER PREGNANCY, CLOSER TO HOME"
INDIC_NAME = "मातृ · মাতৃ"

# One entry per page: (page file, short name, plain question, colour, icon)
# Icons are drawn from core/icons.py.
MODULES_UI = [
    ("pages/1_Anaemia_Eye_Photo.py", "Eye photo", "Is the mother anaemic?", "#d6336c", "eye"),
    ("pages/2_Head_Size_Gestational_Age.py", "Head size", "How many weeks is the baby?", "#1f6fd0", "baby"),
    ("pages/3_Blind_Sweep_Growth.py", "Easy scan", "Is the baby growing well?", "#0e9a8a", "wave"),
    ("pages/4_Scan_Quality_Guide.py", "Scan guide", "Is this a good picture?", "#7048e8", "frame"),
    ("pages/5_Labour_Progress.py", "Labour scan", "Is the baby's head coming down?", "#e8590c", "angle"),
    ("pages/6_CTG_Photo_Reader.py", "CTG photo", "Is the baby's heartbeat normal?", "#c92a2a", "pulse"),
    ("pages/7_Mother_Risk_Score.py", "BP & sugar", "Is the mother at high risk?", "#2b8a3e", "mother"),
    ("pages/8_Full_Visit_Report.py", "Visit report", "All results in one PDF report", "#551803", "report"),
]

# ------------------------------------------------------------ triage words --
# Status codes used everywhere: "green", "yellow", "red" or None.
STATUS_TEXT = {
    "green": "Routine",
    "yellow": "Recheck soon",
    "red": "Refer now",
    None: "Not assessed",
}
STATUS_COLOR = {
    "green": "#1e8e3e",
    "yellow": "#f9ab00",
    "red": "#d93025",
    None: "#80868b",
}

# ------------------------------------------------------------------ models --
# Every model is an ONNX file exported from Kaggle into models/.
# Image models take float32 [1, 3, size, size], RGB, scaled to 0-1 and then
# normalised with ImageNet mean/std (grey ultrasound is copied to 3 channels).
# Classifiers return logits [1, n_labels]; segmenters return logits
# [1, n_classes, size, size] (or [1, 1, size, size] for a single sigmoid mask).
MODELS = {
    "anaemia": {
        "file": "models/anaemia_conjunctiva.onnx",
        "task": "classify",
        "size": 224,
        "labels": ["non_anaemic", "anaemic"],
        "dataset": "Eyes-defy-anemia (IEEE DataPort) + conjunctiva/palm/nail set",
    },
    "fetal_head": {
        "file": "models/fetal_head_seg.onnx",
        "task": "segment",
        "size": 256,
        "classes": {"background": 0, "head": 1},
        "dataset": "HC18 (Zenodo 1327317)",
    },
    "sweep_frame": {
        "file": "models/sweep_frame_cls.onnx",
        "task": "classify",
        "size": 224,
        "labels": ["no_abdomen", "suboptimal", "optimal"],
        "dataset": "ACOUSLIC-AI (Zenodo 12697994)",
    },
    "sweep_abdomen": {
        "file": "models/sweep_abdomen_seg.onnx",
        "task": "segment",
        "size": 256,
        "classes": {"background": 0, "abdomen": 1},
        "dataset": "ACOUSLIC-AI (Zenodo 12697994)",
    },
    "fetal_plane": {
        "file": "models/fetal_plane_cls.onnx",
        "task": "classify",
        "size": 224,
        "labels": [
            "Fetal abdomen",
            "Fetal brain",
            "Fetal femur",
            "Fetal thorax",
            "Maternal cervix",
            "Other",
        ],
        "dataset": "FETAL_PLANES_DB (Zenodo 3904280)",
    },
    "labour_seg": {
        "file": "models/labour_psfh_seg.onnx",
        "task": "segment",
        "size": 256,
        # Same label values as PSFHS / IUGC masks: 1 = pubic symphysis, 2 = fetal head
        "classes": {"background": 0, "pubic_symphysis": 1, "fetal_head": 2},
        "dataset": "PSFHS (Zenodo 10969427) / IUGC video set (Zenodo 17655183)",
    },
    "ctg": {
        "file": "models/ctg_features_cls.onnx",
        "task": "tabular",
        "labels": ["normal", "suspect", "pathological"],
        "dataset": "UCI Cardiotocography / CTU-UHB (see README)",
    },
    "maternal_risk": {
        "file": "models/maternal_risk.onnx",
        "task": "tabular",
        # Input order must match the training columns of the UCI dataset
        "inputs": ["Age", "SystolicBP", "DiastolicBP", "BS", "BodyTemp", "HeartRate"],
        "labels": ["low risk", "mid risk", "high risk"],
        "dataset": "UCI Maternal Health Risk (id 863)",
    },
}

# How a model's label turns into a colour (None = guidance only, no colour).
LABEL_STATUS = {
    "anaemia": {"non_anaemic": "green", "anaemic": "yellow"},
    "ctg": {"normal": "green", "suspect": "yellow", "pathological": "red"},
    "maternal_risk": {"low risk": "green", "mid risk": "yellow", "high risk": "red"},
}

# ------------------------------------------------ advice in the PDF report --
# What the health worker should do for each test and colour. Check the wording
# with Prof. Mandal / a clinician before field use.
TEST_ADVICE = {
    "Anaemia (eye photo)": {
        "yellow": "Get a haemoglobin (Hb) blood test at the sub-centre or PHC within one week.",
        "red": "Go to the PHC / CHC today for a haemoglobin test and treatment.",
    },
    "Head size": {
        "yellow": "Repeat the scan, or show it to a doctor, within one week.",
        "red": "Refer to the PHC / CHC for a doctor's scan.",
    },
    "Blind sweep (AC)": {
        "yellow": "Repeat the sweep, or show it to a doctor, within one week.",
        "red": "Refer to the PHC / CHC for a doctor's scan.",
    },
    "Labour progress": {
        "yellow": "Tell the nurse or doctor in charge now and repeat the check soon.",
        "red": "Call the doctor now / refer to the CHC.",
    },
    "CTG photo": {
        "yellow": "Show this CTG strip to the nurse or doctor in charge now.",
        "red": "Call the doctor now / refer to the CHC.",
    },
    "Mother's risk score": {
        "yellow": "Recheck blood pressure and sugar within one week.",
        "red": "Go to the PHC / CHC today and show these readings to the medical officer.",
    },
}

# --------------------------------------------------- referral thresholds --
# TO BE SET WITH PROF. MANDAL / A CLINICIAN. Leave None to show numbers only.
HC_GA_DIFF_YELLOW_WEEKS = None   # |GA from HC - GA by dates| above this -> yellow
HC_GA_DIFF_RED_WEEKS = None      # ... above this -> red
AOP_YELLOW_BELOW_DEG = None      # angle of progression below this -> yellow
AOP_RED_BELOW_DEG = None         # ... below this -> red

# CTG event definitions (FIGO 2015 / ACOG wording; change only with a clinician)
CTG = {
    "resample_hz": 4.0,              # CTU-UHB is stored at 4 Hz
    "accel_min_rise_bpm": 15.0,      # acceleration: at least 15 bpm above baseline
    "accel_min_dur_s": 15.0,         # ... lasting at least 15 s
    "accel_max_dur_s": 600.0,        # ... and less than 10 min
    "decel_min_drop_bpm": 15.0,      # deceleration: at least 15 bpm below baseline
    "decel_min_dur_s": 15.0,
    "decel_prolonged_s": 180.0,      # prolonged deceleration: more than 3 min
    "decel_pathological_s": 300.0,   # FIGO: one deceleration > 5 min is pathological
    "baseline_normal": (110.0, 160.0),
    "baseline_pathological_below": 100.0,
    "variability_normal": (5.0, 25.0),
}
