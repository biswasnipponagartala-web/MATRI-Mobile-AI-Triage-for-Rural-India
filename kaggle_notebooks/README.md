# Kaggle notebooks for MATRI

One notebook per model. Each one gets its data, trains, tests on images it
has never seen, and saves the `.onnx` file with the exact name the app needs.
Open each one on Kaggle with **File → Import Notebook**, then **Run All**.

| Notebook | Makes (put in `models/`) | App page | Data | Accelerator | Time |
|---|---|---|---|---|---|
| `01_maternal_risk.ipynb` | `maternal_risk.onnx` | 7 BP & sugar | *Add Input* → “Maternal Health Risk” | None | 2 min |
| `02_ctg_fetal_health.ipynb` | `ctg_features_cls.onnx` | 6 CTG photo | *Add Input* → “fetal health classification” | None | 3 min |
| `03_fetal_planes.ipynb` | `fetal_plane_cls.onnx` | 4 Scan guide | downloads itself (Zenodo, 2.1 GB) | GPU | 40–60 min |
| `04_fetal_head_hc18.ipynb` | `fetal_head_seg.onnx` | 2 Head size | downloads itself (Zenodo, 133 MB) | GPU | 20–30 min |
| `05_labour_psfhs.ipynb` | `labour_psfh_seg.onnx` | 5 Labour scan | downloads itself (Zenodo, 132 MB) | GPU | 30 min |
| `06_anaemia_eye.ipynb` | `anaemia_conjunctiva.onnx` | 1 Eye photo | you upload Eyes-defy-anemia as a **private** Kaggle dataset | GPU | 10 min |
| `07_blind_sweep_acouslic.ipynb` | `sweep_frame_cls.onnx`, `sweep_abdomen_seg.onnx` | 3 Easy scan | reads 80 sweeps from Zenodo (non-commercial licence) | GPU | 1–2 h |

Every notebook also saves `<name>_metrics.json` (test accuracy, Dice, HC error
in mm, etc.) for your report or paper.

The models are small (about 16 MB each), so they can be uploaded on the GitHub
website (limit 25 MB per file).

The full step-by-step guide is in `../STEPS_KAGGLE_GITHUB.md`.
