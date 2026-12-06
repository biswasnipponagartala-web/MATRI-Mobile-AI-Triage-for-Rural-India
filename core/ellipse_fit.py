"""Ellipse fitting, circumference and gestational age from head size.

Head circumference -> gestational age uses Hadlock et al. (1984):
    MA (weeks) = 8.96 + 0.540*HC + 0.0003*HC^3,  HC in cm,
derived for 14-42 menstrual weeks. Ellipse perimeter uses Ramanujan's
second approximation.
"""
import math

import cv2
import numpy as np

HADLOCK_VALID_WEEKS = (14.0, 42.0)


def largest_contour(mask: np.ndarray):
    m = (mask > 0).astype(np.uint8)
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)
    return c if len(c) >= 5 else None


def fit_ellipse(mask: np.ndarray):
    """Least-squares ellipse fitted to the largest blob of a binary mask.

    Returns {cx, cy, w, h, angle} in OpenCV's RotatedRect convention
    (full axis lengths w, h; angle in degrees), or None.
    """
    c = largest_contour(mask)
    if c is None:
        return None
    (cx, cy), (w, h), ang = cv2.fitEllipse(c)
    return {"cx": float(cx), "cy": float(cy), "w": float(w), "h": float(h), "angle": float(ang)}


def ellipse_points(e: dict, n: int = 720) -> np.ndarray:
    """n points (x, y) on the fitted ellipse."""
    t = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    th = math.radians(e["angle"])
    a, b = e["w"] / 2.0, e["h"] / 2.0
    x = e["cx"] + a * np.cos(t) * math.cos(th) - b * np.sin(t) * math.sin(th)
    y = e["cy"] + a * np.cos(t) * math.sin(th) + b * np.sin(t) * math.cos(th)
    return np.stack([x, y], axis=1)


def major_axis_endpoints(e: dict):
    """Ends of the long axis, returned as (left_point, right_point)."""
    th = math.radians(e["angle"])
    if e["h"] >= e["w"]:
        half, d = e["h"] / 2.0, np.array([-math.sin(th), math.cos(th)])
    else:
        half, d = e["w"] / 2.0, np.array([math.cos(th), math.sin(th)])
    c = np.array([e["cx"], e["cy"]])
    p, q = c - half * d, c + half * d
    return (p, q) if p[0] <= q[0] else (q, p)


def ramanujan_perimeter(a: float, b: float) -> float:
    """Perimeter of an ellipse with semi-axes a, b (Ramanujan II)."""
    if a + b == 0:
        return 0.0
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1.0 + 3.0 * h / (10.0 + math.sqrt(4.0 - 3.0 * h)))


def circumference_px(e: dict) -> float:
    return ramanujan_perimeter(e["w"] / 2.0, e["h"] / 2.0)


def hadlock_ga_weeks_from_hc(hc_mm: float) -> float:
    hc_cm = hc_mm / 10.0
    return 8.96 + 0.540 * hc_cm + 0.0003 * hc_cm ** 3


def line_width(img: np.ndarray) -> int:
    return max(2, int(round(min(img.shape[:2]) / 300)))


def draw_ellipse(img: np.ndarray, e: dict, color=(0, 255, 0)) -> np.ndarray:
    out = np.ascontiguousarray(img.copy())
    if out.ndim == 2:
        out = cv2.cvtColor(out, cv2.COLOR_GRAY2RGB)
    pts = np.round(ellipse_points(e)).astype(np.int32)
    cv2.polylines(out, [pts], True, color, line_width(out))
    return out


def outline_brightness_ratio(img: np.ndarray, e: dict) -> float:
    """How bright the image is along the fitted outline, compared with the scan.

    The skull is the brightest ring in a head scan, so a correct outline gives
    a ratio well above 1; an outline from the wrong mask lies on dark tissue.
    """
    g = img if img.ndim == 2 else cv2.cvtColor(np.ascontiguousarray(img[..., :3]), cv2.COLOR_RGB2GRAY)
    band = np.zeros(g.shape[:2], np.uint8)
    t = max(3, int(round(min(g.shape[:2]) / 60)))
    cv2.ellipse(band, ((e["cx"], e["cy"]), (e["w"], e["h"]), e["angle"]), 1, t)
    tissue = g > 10
    if band.sum() == 0 or tissue.sum() == 0:
        return float("nan")
    return float(g[band > 0].mean() / (g[tissue].mean() + 1.0))
