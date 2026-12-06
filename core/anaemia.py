"""Colour features of the inner eyelid (palpebral conjunctiva) for anaemia.

Pale conjunctiva = less red. The white of the eye (sclera) is used as a
reference to remove the colour cast of the light before measuring.
"""
import cv2
import numpy as np


def crop(img: np.ndarray, box: tuple) -> np.ndarray:
    x0, y0, x1, y1 = box
    return img[y0:y1, x0:x1]


def white_balance(img: np.ndarray, white_box: tuple, target: float = 220.0) -> np.ndarray:
    """Scale R, G, B so the chosen white-of-eye patch becomes neutral grey."""
    ref = crop(img, white_box).reshape(-1, 3).astype(np.float32)
    if ref.size == 0:
        return img
    ref_mean = np.median(ref, axis=0)
    gains = target / np.maximum(ref_mean, 1.0)
    out = img.astype(np.float32) * gains
    return np.clip(out, 0, 255).astype(np.uint8)


def conjunctiva_features(img: np.ndarray, box: tuple) -> dict:
    patch = crop(img, box)
    if patch.size == 0:
        return {}
    rgb = patch.reshape(-1, 3).astype(np.float64) + 1.0
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    lab = cv2.cvtColor(patch, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float64)
    hsv = cv2.cvtColor(patch, cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(np.float64)
    return {
        "a_star_mean": float(np.mean(lab[:, 1] - 128.0)),  # redness (CIELAB a*)
        "L_mean": float(np.mean(lab[:, 0] * 100.0 / 255.0)),
        "erythema_index": float(np.mean(np.log10(r) - np.log10(g)) * 100.0),
        "red_fraction": float(np.mean(r / (r + g + b))),
        "saturation_mean": float(np.mean(hsv[:, 1] / 255.0)),
    }


def draw_boxes(img: np.ndarray, boxes: list) -> np.ndarray:
    out = np.ascontiguousarray(img.copy())
    t = max(2, int(round(min(img.shape[:2]) / 250)))
    for (x0, y0, x1, y1), col in boxes:
        cv2.rectangle(out, (x0, y0), (x1, y1), col, t)
    return out
