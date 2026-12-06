"""Angle of progression (AoP) and head-symphysis distance (HSD).

Landmarks follow the IUGC 2024 evaluation code and Niu et al. 2026
(Sci Data, doi:10.1038/s41597-026-06900-5):
  P1, P2 = ends of the long axis of the ellipse fitted to the pubic
           symphysis (P2 = the right-hand end in the image),
  P4     = point where a line from P2 touches the ellipse fitted to the
           fetal head (tangent point),
  P3     = point on the head ellipse closest to P2.
  AoP = angle P1-P2-P4,  HSD = |P2 P3|.
Of the two tangents from P2, P4 is the one the IUGC code takes: seen from
P2, it lies on the side where cross(head_centre - P2, P4 - P2) < 0 in image
coordinates (checked against that code on synthetic masks).
"""
import cv2
import numpy as np

from core.ellipse_fit import ellipse_points, fit_ellipse, line_width, major_axis_endpoints


def _angle_deg(vertex: np.ndarray, a: np.ndarray, pts: np.ndarray) -> np.ndarray:
    v1 = a - vertex
    v2 = pts - vertex
    cos = (v2 @ v1) / (np.linalg.norm(v2, axis=1) * np.linalg.norm(v1) + 1e-12)
    return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))


def _tangent_index(head: np.ndarray, p: np.ndarray, centre: np.ndarray):
    """Index of the tangent point from p on the head ellipse (IUGC side)."""
    d = np.roll(head, -1, axis=0) - np.roll(head, 1, axis=0)  # direction along the ellipse
    v = head - p
    cr = v[:, 0] * d[:, 1] - v[:, 1] * d[:, 0]                # 0 where v is tangent
    idx = np.flatnonzero(np.sign(cr) != np.sign(np.roll(cr, -1)))
    if len(idx) < 2:
        return None
    u = centre - p
    side = u[0] * v[idx, 1] - u[1] * v[idx, 0]
    pick = idx[side < 0]
    if len(pick) == 0:
        return None
    # refine: of the two samples around the sign change, take the one nearer zero
    k = int(pick[0])
    k2 = (k + 1) % len(head)
    return k if abs(cr[k]) <= abs(cr[k2]) else k2


def aop_hsd(labels: np.ndarray, ps_label: int = 1, fh_label: int = 2, mm_per_px=None) -> dict:
    ps = fit_ellipse(labels == ps_label)
    fh = fit_ellipse(labels == fh_label)
    if ps is None:
        return {"ok": False, "reason": "Pubic symphysis not found in the mask."}
    if fh is None:
        return {"ok": False, "reason": "Fetal head not found in the mask."}
    p1, p2 = major_axis_endpoints(ps)
    head = ellipse_points(fh, 7200)
    inside = cv2.pointPolygonTest(
        head.astype(np.float32).reshape(-1, 1, 2), (float(p2[0]), float(p2[1])), False
    ) >= 0
    angles = _angle_deg(p2, p1, head)
    i = _tangent_index(head, p2, np.array([fh["cx"], fh["cy"]]))
    if i is None:  # P2 inside the head outline: no tangent exists
        i = int(np.argmax(angles))
    dist = np.linalg.norm(head - p2, axis=1)
    j = int(np.argmin(dist))
    hsd_px = float(dist[j])
    return {
        "ok": True,
        "aop_deg": float(angles[i]),
        "hsd_px": hsd_px,
        "hsd_mm": hsd_px * mm_per_px if mm_per_px else None,
        "p1": p1, "p2": p2, "p3": head[j], "p4": head[i],
        "ps_ellipse": ps, "fh_ellipse": fh,
        "p2_inside_head": bool(inside),
    }


def draw(img: np.ndarray, res: dict) -> np.ndarray:
    out = np.ascontiguousarray(img.copy())
    if out.ndim == 2:
        out = cv2.cvtColor(out, cv2.COLOR_GRAY2RGB)
    t = line_width(out)
    for e, col in ((res["ps_ellipse"], (255, 200, 0)), (res["fh_ellipse"], (0, 220, 255))):
        cv2.polylines(out, [np.round(ellipse_points(e)).astype(np.int32)], True, col, t)
    P = {k: tuple(int(round(v)) for v in res[k]) for k in ("p1", "p2", "p3", "p4")}
    cv2.line(out, P["p1"], P["p2"], (255, 80, 80), t)
    cv2.line(out, P["p2"], P["p4"], (255, 80, 80), t)
    cv2.line(out, P["p2"], P["p3"], (120, 255, 120), t)
    for k in P:
        cv2.circle(out, P[k], 2 * t, (255, 255, 255), -1)
    return out
