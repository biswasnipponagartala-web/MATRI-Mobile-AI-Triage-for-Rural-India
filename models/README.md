# Models (train on Kaggle, export to ONNX, put here)

Ready-to-run Kaggle notebooks that make each file below: `../kaggle_notebooks/`.

Each page works without its model: it shows the measurements, and gives no
colour. When the ONNX file with the exact name below is in this folder, the
page uses it automatically. Names and settings live in `config.py` (`MODELS`).

## Image models: common input format

- Input: float32 tensor `[1, 3, S, S]`, RGB, pixel/255, then ImageNet
  normalisation (mean 0.485, 0.456, 0.406; std 0.229, 0.224, 0.225).
  Grey ultrasound is copied into 3 channels.
- Classifier output: logits `[1, n_labels]` in the label order below.
- Segmenter output: logits `[1, n_classes, S, S]` (argmax is taken), or
  `[1, 1, S, S]` for one sigmoid mask (> 0 = foreground).
- Export from PyTorch with
  `torch.onnx.export(model, torch.randn(1, 3, S, S), "name.onnx", opset_version=17, input_names=["input"], output_names=["output"])`.

| File | Page | S | Output | Train on |
|---|---|---|---|---|
| `anaemia_conjunctiva.onnx` | 1 | 224 | `non_anaemic`, `anaemic` | Eyes-defy-anemia: train on **conjunctiva crops** (the app sends the green box) |
| `fetal_head_seg.onnx` | 2 | 256 | 0 background, 1 head | HC18: fill the annotation outlines to make solid masks |
| `sweep_frame_cls.onnx` | 3 | 224 | `no_abdomen`, `suboptimal`, `optimal` | ACOUSLIC-AI frames (from its mask labels) |
| `sweep_abdomen_seg.onnx` | 3 | 256 | 0 background, 1 abdomen | ACOUSLIC-AI masks |
| `fetal_plane_cls.onnx` | 4 | 224 | Fetal abdomen, Fetal brain, Fetal femur, Fetal thorax, Maternal cervix, Other | FETAL_PLANES_DB (merge its "Plane" column into these 6) |
| `labour_psfh_seg.onnx` | 5 | 256 | 0 background, 1 pubic symphysis, 2 fetal head | PSFHS and/or the IUGC video set |

## Tabular models

Export scikit-learn models with
`skl2onnx.to_onnx(clf, X[:1].astype("float32"), options={id(clf): {"zipmap": False}})`
so that the second output is a plain probability array.

| File | Page | Inputs (in this order) | Labels |
|---|---|---|---|
| `maternal_risk.onnx` | 7 | Age, SystolicBP, DiastolicBP, BS, BodyTemp, HeartRate | low risk, mid risk, high risk |
| `ctg_features_cls.onnx` | 6 | the 13 columns in `core/ctg_digitize.py` → `UCI_LIKE_COLUMNS` | normal, suspect, pathological |

Label order must match `labels` in `config.py` (for sklearn, sort the class
names the same way or map them to 0, 1, 2 before training).

**Note on the CTG model.** The UCI features were made by SisPorto software;
the photo reader only approximates them. Two options:
1. quick: train on the UCI table (Kaggle "fetal_health.csv") using just the
   13 columns, and accept the mismatch; or
2. better: run `core/ctg_digitize.features()` on the raw CTU-UHB signals
   (PhysioNet) so training and app use the same feature code, and use the
   umbilical pH (or expert labels) as the target.
