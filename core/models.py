"""Loading and running the ONNX models exported from Kaggle."""
import pathlib

import cv2
import numpy as np
import streamlit as st

import config

try:
    import onnxruntime as ort
except Exception:  # onnxruntime missing: every page still works without models
    ort = None

ROOT = pathlib.Path(__file__).resolve().parents[1]
_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def model_file(key: str) -> pathlib.Path:
    return ROOT / config.MODELS[key]["file"]


def available(key: str) -> bool:
    return ort is not None and model_file(key).exists()


@st.cache_resource(show_spinner=False)
def _session(path: str):
    return ort.InferenceSession(path, providers=["CPUExecutionProvider"])


def _to_rgb(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        img = np.stack([img] * 3, axis=-1)
    return img[..., :3]


def preprocess(img: np.ndarray, size: int) -> np.ndarray:
    """RGB uint8 HxWx3 -> float32 [1, 3, size, size], ImageNet-normalised."""
    x = cv2.resize(_to_rgb(img), (size, size), interpolation=cv2.INTER_LINEAR)
    x = (x.astype(np.float32) / 255.0 - _MEAN) / _STD
    return x.transpose(2, 0, 1)[None].astype(np.float32)


def _softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()


def classify(key: str, img: np.ndarray) -> dict:
    """Return {label: probability} for an image classifier."""
    spec = config.MODELS[key]
    sess = _session(str(model_file(key)))
    x = preprocess(img, spec["size"])
    logits = np.asarray(sess.run(None, {sess.get_inputs()[0].name: x})[0]).reshape(-1)
    probs = _softmax(logits.astype(np.float64))
    return dict(zip(spec["labels"], probs.tolist()))


def segment(key: str, img: np.ndarray) -> np.ndarray:
    """Return an integer label mask with the same height and width as img."""
    spec = config.MODELS[key]
    sess = _session(str(model_file(key)))
    x = preprocess(img, spec["size"])
    out = np.asarray(sess.run(None, {sess.get_inputs()[0].name: x})[0])[0]
    if out.shape[0] == 1:  # single sigmoid channel
        small = (out[0] > 0).astype(np.uint8)
    else:
        small = out.argmax(axis=0).astype(np.uint8)
    h, w = img.shape[:2]
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)


def predict_tabular(key: str, values: list) -> dict:
    """Run a tabular classifier (e.g. sklearn exported with skl2onnx, zipmap off).

    Returns {label: probability}. Works with models whose outputs are
    probabilities [1, n], logits [1, n], or a single predicted label.
    """
    spec = config.MODELS[key]
    labels = spec["labels"]
    sess = _session(str(model_file(key)))
    x = np.asarray(values, dtype=np.float32).reshape(1, -1)
    outputs = sess.run(None, {sess.get_inputs()[0].name: x})
    for out in outputs:
        arr = np.asarray(out)
        if arr.dtype.kind == "f" and arr.size == len(labels):
            p = arr.reshape(-1).astype(np.float64)
            if p.min() < 0 or abs(p.sum() - 1.0) > 1e-3:
                p = _softmax(p)
            return dict(zip(labels, p.tolist()))
    label = np.asarray(outputs[0]).reshape(-1)[0]
    if isinstance(label, (bytes, str)):
        label = label.decode() if isinstance(label, bytes) else label
        return {lab: float(lab == label) for lab in labels}
    return {lab: float(i == int(label)) for i, lab in enumerate(labels)}
