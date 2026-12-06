# MATRI: steps to build the website (GitHub → Streamlit → Kaggle)

Do the parts in this order. The website works after Part B (without models it
shows the measurements and says "model not added yet"). Each model you add in
Part D switches on the colour result for its page.

---

## Part A – Put the code on GitHub (10 minutes)

1. Unzip `matri-app.zip` on your laptop. Open the `matri-app` folder.
2. Go to github.com and log in.
3. Top right **+** → **New repository**.
   - Repository name: `matri-app`
   - **Public**
   - Do **not** tick "Add a README" (you already have one).
   - Click **Create repository**.
4. On the empty repo page click the link **uploading an existing file**.
5. Select everything **inside** the `matri-app` folder (`Home.py`, `config.py`,
   `requirements.txt`, `README.md`, `STEPS_KAGGLE_GITHUB.md`, `.gitignore`,
   and the folders `.streamlit`, `assets`, `core`, `kaggle_notebooks`, `models`,
   `pages`) and drag them onto the page.
6. Scroll down → **Commit changes**.
7. Check the repo page: `Home.py` and `requirements.txt` must be at the top
   level, not inside another `matri-app` folder.
8. Check that the `.streamlit` folder is there (it holds the saffron colours).
   On a Mac, folders starting with a dot are hidden: press **Cmd + Shift + .**
   in Finder to see it. If it did not upload: **Add file → Create new file**,
   type the name `.streamlit/config.toml`, paste the contents of your local
   `.streamlit/config.toml`, and commit.

GitHub website limits: 25 MB per file, 100 files per upload. MATRI is under both.

---

## Part B – Make the website on Streamlit Community Cloud (10 minutes)

1. Go to **share.streamlit.io** → **Continue with GitHub** → allow access.
2. Click **Create app** (or **New app**) → deploy from GitHub.
3. Fill in:
   - Repository: `your-github-name/matri-app`
   - Branch: `main`
   - Main file path: **`Home.py`**
   - App URL: choose a name, e.g. `matri-iitkgp` → `https://matri-iitkgp.streamlit.app`
4. **Advanced settings** → Python version **3.12** → Save.
   (The Python version cannot be changed later without deleting and
   redeploying the app.)
5. Click **Deploy**. The first build takes a few minutes.
6. From now on, every change you commit on GitHub updates the website by itself.

---

## Part C – Train the models on Kaggle (one notebook per model)

### C1. Once only

1. Make a Kaggle account (kaggle.com).
2. Profile picture → **Settings** → **Phone verification**. Without this you
   get no GPU and no Internet in notebooks. You get about 30 GPU hours a week.

### C2. For each notebook in `kaggle_notebooks/`

1. kaggle.com → **Create** → **New Notebook**.
2. Menu **File** → **Import Notebook** → choose the `.ipynb` file from the
   `kaggle_notebooks` folder.
3. Right-hand panel → **Settings**:
   - **Accelerator**: `GPU T4 x2` (or `GPU P100`) for notebooks 03–07;
     `None` for 01 and 02.
   - **Internet**: **On**.
4. Data (only for these three):
   - **01**: right panel → **Add Input** → search "Maternal Health Risk" → **+**.
   - **02**: **Add Input** → search "fetal health classification" → **+**.
   - **06**: download Eyes-defy-anemia from IEEE DataPort on your laptop (free
     login). On Kaggle: **Create → New Dataset** → upload the zip → keep it
     **Private** → Create. Then in the notebook **Add Input** → **Your Datasets**
     → add it.
   - 03, 04, 05 and 07 download their data from Zenodo by themselves.
5. Click **Run All**. For long ones (03 and 07) use **Save Version → Save & Run
   All (Commit)** instead: it runs in the background and you can close the
   browser.
6. At the end, read the test results the notebook prints (accuracy, Dice, head
   circumference error in mm).
7. Download the model: right panel → **Output** → `/kaggle/working` → the
   `.onnx` file → **⋮** → **Download**. (After a commit: open the notebook →
   **Output** tab.) Also download the `_metrics.json` file for your report.

| Notebook | Makes | Page | Accelerator | Time |
|---|---|---|---|---|
| 01_maternal_risk | `maternal_risk.onnx` | 7 BP & sugar | None | 2 min |
| 02_ctg_fetal_health | `ctg_features_cls.onnx` | 6 CTG photo | None | 3 min |
| 03_fetal_planes | `fetal_plane_cls.onnx` | 4 Scan guide | GPU | 40–60 min |
| 04_fetal_head_hc18 | `fetal_head_seg.onnx` | 2 Head size | GPU | 20–30 min |
| 05_labour_psfhs | `labour_psfh_seg.onnx` | 5 Labour scan | GPU | 30 min |
| 06_anaemia_eye | `anaemia_conjunctiva.onnx` | 1 Eye photo | GPU | 10 min |
| 07_blind_sweep_acouslic | `sweep_frame_cls.onnx` + `sweep_abdomen_seg.onnx` | 3 Easy scan | GPU | 1–2 h |

Start with 01 and 02 (fast, no GPU), then 04 and 05, then 03, 06, and 07 last.

---

## Part D – Add each model to the website

1. On GitHub open your repo → click the **models** folder.
2. **Add file** → **Upload files** → drop the `.onnx` file (keep its name
   exactly) → **Commit changes**. Each model is about 16 MB, under the 25 MB
   website limit.
3. Wait 1–2 minutes; Streamlit rebuilds by itself. If the page still says
   "model not added yet", open your app → **Manage app** (bottom right) →
   **⋮** → **Reboot app**.
4. Open the page and test it with a sample image.

---

## Part E – Before showing it to anyone

- Set the warning cut-offs in `config.py` (`HC_GA_DIFF_*`, `AOP_*`) and the
  advice text (`TEST_ADVICE`) with Prof. Mandal.
- Put the test numbers from the `_metrics.json` files in your report.
- Licences: ACOUSLIC-AI is **non-commercial** (CC BY-NC-SA 4.0); keep the
  Eyes-defy-anemia data private on Kaggle; cite every dataset.
- Use with real patients needs ethics committee approval.

---

## If something goes wrong

| Problem | Fix |
|---|---|
| No "Internet" switch in Kaggle settings | Phone-verify your Kaggle account (C1). |
| Notebook prints "no GPU" | Settings → Accelerator → GPU, then Run All again. |
| Zenodo download stops | Run the cell again. Or download the zip on your laptop, upload it as a Kaggle dataset (for PSFHS put "psfhs" in the dataset name), add it with Add Input; the notebook finds it. |
| 06 says "No eyelid images with Hb values found" | It prints the files it sees. Change `IMAGE_KEYWORD` or `HB_KEYWORDS` in its first cell. |
| Streamlit: "Error installing requirements" | Delete the app and deploy again with Python 3.12 (B4). |
| Page says "model not added yet" | The file must be in `models/` with the exact name from the table. |
| Website is sleeping | Free apps sleep when nobody uses them; click the wake-up button and wait a minute. |
