# MATRI – Mobile AI Triage for Rural India

Pregnancy screening support for village health workers (ASHA/ANM), where a
gynaecologist or radiologist is not always available.

*Under the supervision of Prof. Subhamoy Mandal, School of Medical Science and
Technology, IIT Kharagpur.*

Each page measures one thing and gives a colour: **green** (routine),
**yellow** (recheck soon) or **red** (refer now to the PHC/CHC). The Full
Visit Report combines them (the most serious colour wins), reads the result
aloud in Bengali, Hindi or English, and gives a downloadable report.

| Page | Input | Works today (no model) | Needs a Kaggle model for |
|---|---|---|---|
| 1 Anaemia from eye photo | phone photo of inner eyelid | colour correction with the white of the eye; redness (a*), erythema index | anaemic / non-anaemic |
| 2 Head size | head ultrasound | ellipse fit, HC (Ramanujan), weeks by Hadlock 1984, from an uploaded mask | finding the head |
| 3 Blind sweep | sweep video | pseudo-event motion curve, steadiest frames, AC from an uploaded mask | best-frame choice, abdomen mask |
| 4 Scan-quality guide | any ultrasound frame | – | view classifier |
| 5 Labour progress | transperineal ultrasound | AoP and HSD (IUGC landmark rules) from an uploaded mask | PS / head segmentation |
| 6 CTG photo reader | photo of paper CTG strip | curve tracing, baseline, variability, accelerations, decelerations, simplified FIGO 2015 check | optional extra classifier |
| 7 Mother's risk score | age, BP, sugar, temperature, pulse | – | low / mid / high risk |
| 8 Full visit report | – | combines everything | – |

"Research mode" on pages 2, 3 and 5 lets you upload a ground-truth mask from
the dataset, so you can check the geometry before the models are trained.

## Step-by-step: make the MATRI app (saffron, colourful, PDF report)

**Step 1 – Install once.** Python 3.10+ and Git. Unzip `matri-app.zip`.

**Step 2 – Run it on your laptop.**
```bash
cd matri-app
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run Home.py
```
The browser opens at http://localhost:8501 with the saffron poster-style home page
(logos, idea, 8 colourful cards, safety). Needs internet once for the fonts.

**Step 3 – Check the two logos.** `assets/iitkgp_logo.png` and
`assets/iitkgp_platinum_jubilee_logo.png` are already there. Replace them with
your own files (same names) if you want sharper ones. They appear on the home
page and on every page of the PDF.

**Step 4 – Change your name / supervisor line (optional).** Edit `config.py`:
`DEVELOPER_LINE`, `SUPERVISION_LINE`, `TAGLINE_BAND`. For colours change the
`colour` of each card in `MODULES_UI` (home page and PDF share them).

**Step 5 – Train on Kaggle and add the models.** Use the ready notebooks in
`kaggle_notebooks/` (one per model; import on Kaggle and press Run All). Each
saves the `.onnx` file with the right name; put it in `models/`. Until then the
pages still work with the maths-only parts and "research mode" (upload a mask),
and show "model not added yet" where needed.

**Step 6 – Use the app and get the PDF.** On each page upload the photo/scan, read
the colour, press **Add to today's visit report**. Open **Full Visit Report**,
type patient name, age, weeks, village and health worker, then press
**Download PDF report**. The PDF looks like a diagnostic-centre report: saffron
header with both logos, patient box, report number and time (IST), a results
table with a green / yellow / red box for each test, the result images, advice,
colour key, signature lines for the screening worker and medical officer.
See `MATRI_sample_report.pdf` for how it looks.

**Step 7 – Put it online (free).** Full click-by-click steps for GitHub,
Streamlit Community Cloud and Kaggle are in **`STEPS_KAGGLE_GITHUB.md`**. In
short: upload this folder to a public GitHub repo, deploy on
share.streamlit.io with main file **`Home.py`** and Python **3.12**, then upload
each trained `.onnx` file into `models/`.

## Settings you must agree with Prof. Mandal / a clinician

All in `config.py`:
- `HC_GA_DIFF_YELLOW_WEEKS`, `HC_GA_DIFF_RED_WEEKS` – when head size vs dates is worrying
- `AOP_YELLOW_BELOW_DEG`, `AOP_RED_BELOW_DEG` – when the angle of progression is worrying
- `LABEL_STATUS` – which model label gives which colour
- `CTG` – CTG event definitions (now FIGO 2015 wording)

While a threshold is `None`, the page shows the number but no colour. Nothing
here was set by guesswork.

## Formulas used

- Ellipse perimeter (Ramanujan II): `π(a+b)(1 + 3h / (10 + √(4 − 3h)))`, `h = ((a−b)/(a+b))²`
- Weeks from head circumference (Hadlock 1984): `8.96 + 0.540·HC + 0.0003·HC³`, HC in cm, valid 14–42 weeks
- AoP: angle P1-P2-P4, with P1, P2 the ends of the pubic-symphysis ellipse's long
  axis (P2 = right end) and P4 the tangent point on the head ellipse; HSD = distance
  from P2 to the nearest head-ellipse point (same rules as the IUGC 2024 evaluation code)
- Pseudo-events: a pixel fires ON/OFF when its log brightness changes by more than
  the threshold since its last event

## Datasets (for the Kaggle notebooks)

- Eyes-defy-anemia – IEEE DataPort
- HC18 – Zenodo 1327317
- ACOUSLIC-AI – Zenodo 12697994 (CC BY-NC-SA, non-commercial)
- FETAL_PLANES_DB – Zenodo 3904280
- PSFHS – Zenodo 10969427; intrapartum video set – Zenodo 17655183
- UCI Cardiotocography (Kaggle "fetal_health.csv"); CTU-UHB on PhysioNet
- UCI Maternal Health Risk (id 863)

See `models/README.md` for file names, input sizes and label orders.

## Safety and ethics

- Screening aid only; every red or yellow result means "see a doctor".
- The app never predicts or shows the sex of the baby (PCPNDT Act).
- Uploaded files are processed in memory and deleted; nothing is stored.
- Testing on real women needs IEC (ethics) approval and consent through SMST.
- The public datasets come from other countries; accuracy on Indian women and
  Indian machines must be checked before any field use.
- Have a native speaker check the Bengali and Hindi sentences in `core/voice.py`.
