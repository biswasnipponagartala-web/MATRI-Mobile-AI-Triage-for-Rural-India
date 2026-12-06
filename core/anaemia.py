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
    def _best_window(mask: np.ndarray, score: np.ndarray, sizes, min_fraction: float):
    """Largest window (w, h as fractions of the image) that is mostly inside mask."""
    h, w = mask.shape
    m = mask.astype(np.float32)
    for fw, fh in sizes:
        ww, hh = max(3, int(round(w * fw))), max(3, int(round(h * fh)))
        frac = cv2.boxFilter(m, -1, (ww, hh), normalize=True, borderType=cv2.BORDER_CONSTANT)
        if frac.max() < min_fraction:
            continue
        sc = cv2.boxFilter(score, -1, (ww, hh), normalize=True, borderType=cv2.BORDER_CONSTANT)
        sc = np.where(frac >= min_fraction, sc, -np.inf)
        cy, cx = np.unravel_index(int(np.argmax(sc)), sc.shape)
        x0, y0 = max(0, cx - ww // 2), max(0, cy - hh // 2)
        return x0, y0, min(w, x0 + ww), min(h, y0 + hh)
    return None


def auto_boxes(img: np.ndarray):
    """Guess where the inner eyelid and the white of the eye are (slider percentages)."""
    h, w = img.shape[:2]
    if h < 20 or w < 20:
        return None
    sw = 200
    sh = max(20, int(round(h * sw / w)))
    small = cv2.resize(img[..., :3], (sw, sh), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0] * 100.0 / 255.0
    a = lab[..., 1] - 128.0
    S = cv2.cvtColor(small, cv2.COLOR_RGB2HSV)[..., 1].astype(np.float32) / 255.0
    white = (L >= max(55.0, float(np.percentile(L, 80)))) & (S < 0.30) & (a < 12)
    red = (a >= max(15.0, float(np.percentile(a, 85)))) & (L > 25) & (L < 90)
    wbox = _best_window(white, L, [(0.20, 0.10), (0.14, 0.08), (0.10, 0.06), (0.06, 0.04)], 0.85)
    rbox = _best_window(red, a, [(0.40, 0.12), (0.30, 0.10), (0.20, 0.08), (0.12, 0.06)], 0.80)
    if wbox is None or rbox is None:
        return None

    def pct(box):
        x0, y0, x1, y1 = box
        px = lambda v, n: int(np.clip(round(v / n * 100), 0, 100))
        return (px(x0, sw), max(px(x1, sw), px(x0, sw) + 1)), (px(y0, sh), max(px(y1, sh), px(y0, sh) + 1))

    (cx, cy), (wx, wy) = pct(rbox), pct(wbox)
    return {"cx": cx, "cy": cy, "wx": wx, "wy": wy}


def box_checks(img: np.ndarray, white_box: tuple, conj_feats: dict) -> list:
    """Plain-language warnings when a box looks misplaced."""
    msgs = []
    patch = crop(img, white_box) if white_box is not None else np.zeros((0, 0, 3), np.uint8)
    if patch.size:
        L = cv2.cvtColor(patch, cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) * 100 / 255
        S = cv2.cvtColor(patch, cv2.COLOR_RGB2HSV)[..., 1].astype(np.float32) / 255
        if np.median(L) < 55 or np.median(S) > 0.35:
            msgs.append("The **blue box** does not look like the white of the eye (it is too dark or too "
                        "coloured). Move it onto the white part, or the colour correction will be wrong.")
    if conj_feats and conj_feats.get("a_star_mean", 99) < 8:
        msgs.append("Redness is very low. First check that the **green box** is on the pink inner eyelid, "
                    "not on skin or eyelashes. If it is on the eyelid, the eyelid is very pale: advise a "
                    "haemoglobin test.")
    return msgs
    t = max(2, int(round(min(img.shape[:2]) / 250)))
    for (x0, y0, x1, y1), col in boxes:
        cv2.rectangle(out, (x0, y0), (x1, y1), col, t)
    return out
