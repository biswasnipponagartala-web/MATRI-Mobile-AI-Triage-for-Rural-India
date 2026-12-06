"""Read a fetal heart-rate (FHR) curve from a photo of a paper CTG strip.

Steps: crop the FHR panel -> keep dark ink pixels -> follow the curve column
by column -> convert pixels to bpm and seconds -> clean artefacts ->
compute CTG features -> simplified FIGO 2015 check.

Feature definitions (accelerations, decelerations, baseline, variability
band) follow FIGO 2015 / ACOG wording with the numbers in config.CTG.
The "uci_like" features only approximate the SisPorto features of the UCI
Cardiotocography dataset; see README before training a model on them.
"""
import numpy as np
import cv2

UCI_LIKE_COLUMNS = [
    "baseline value",
    "accelerations",
    "light_decelerations",
    "prolongued_decelerations",
    "mean_value_of_short_term_variability",
    "mean_value_of_long_term_variability",
    "histogram_width",
    "histogram_min",
    "histogram_max",
    "histogram_mode",
    "histogram_mean",
    "histogram_median",
    "histogram_variance",
]


# ------------------------------------------------------------- trace ------
def _runs(bool_col: np.ndarray):
    """(start, end) index pairs of True runs; end is exclusive."""
    d = np.diff(np.concatenate([[0], bool_col.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def extract_trace(img: np.ndarray, box: tuple, dark_max: int = 110,
                  max_col_fraction: float = 0.35):
    """Return (y_per_column, ink_mask, crop). y is NaN where no curve found.

    In each column the ink run closest to the previous column's position is
    kept, so grid text or stray marks do not pull the curve away.
    """
    x0, y0, x1, y1 = box
    crop = img[y0:y1, x0:x1]
    gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY) if crop.ndim == 3 else crop
    ink = (gray <= dark_max).astype(np.uint8)
    # drop specks smaller than 4 pixels
    n, lab, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    small = np.flatnonzero(stats[:, cv2.CC_STAT_AREA] < 4)
    ink[np.isin(lab, small[small > 0])] = 0

    H, W = ink.shape
    ys = np.full(W, np.nan)
    prev = None
    for x in range(W):
        col = ink[:, x].astype(bool)
        if not col.any() or col.sum() > max_col_fraction * H:
            continue
        runs = _runs(col)
        centres = np.array([(s + e - 1) / 2.0 for s, e in runs])
        if prev is None:
            k = int(np.argmax([e - s for s, e in runs]))
        else:
            k = int(np.argmin(np.abs(centres - prev)))
        ys[x] = centres[k]
        prev = ys[x]
    return ys, ink, crop


def to_series(ys: np.ndarray, height: int, bpm_top: float, bpm_bottom: float,
              minutes: float, fs: float = 4.0, max_gap_s: float = 5.0):
    """Pixel rows per column -> (time_s, fhr_bpm) sampled at fs Hz."""
    bpm_cols = bpm_top + (ys / max(height - 1, 1)) * (bpm_bottom - bpm_top)
    t_cols = np.linspace(0.0, minutes * 60.0, len(bpm_cols))
    t = np.arange(0.0, minutes * 60.0, 1.0 / fs)
    ok = ~np.isnan(bpm_cols)
    if ok.sum() < 2:
        return t, np.full_like(t, np.nan)
    fhr = np.interp(t, t_cols[ok], bpm_cols[ok])
    # blank out samples inside long gaps (signal loss)
    tv = t_cols[ok]
    idx = np.clip(np.searchsorted(tv, t), 1, len(tv) - 1)
    near = np.minimum(np.abs(t - tv[idx - 1]), np.abs(tv[idx] - t))
    fhr[near > max_gap_s / 2.0] = np.nan
    return t, clean(fhr, fs)


def clean(fhr: np.ndarray, fs: float) -> np.ndarray:
    """Remove impossible values and spikes (>25 bpm from a 5 s median)."""
    f = fhr.copy()
    f[(f < 50) | (f > 220)] = np.nan
    k = max(3, int(5 * fs) | 1)
    pad = k // 2
    padded = np.pad(f, pad, mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(padded, k)
    with np.errstate(all="ignore"):
        med = np.nanmedian(windows, axis=1)
    f[np.abs(f - med) > 25] = np.nan
    return f


# ---------------------------------------------------------- features ------
def _smooth(x: np.ndarray, n: int) -> np.ndarray:
    if n <= 1:
        return x
    ok = ~np.isnan(x)
    num = np.convolve(np.where(ok, x, 0.0), np.ones(n), "same")
    den = np.convolve(ok.astype(float), np.ones(n), "same")
    with np.errstate(all="ignore"):
        out = num / den
    out[~ok] = np.nan
    return out


def features(fhr: np.ndarray, fs: float, cfg: dict):
    """CTG features from a cleaned FHR series. None if under 1 min of signal."""
    ok = ~np.isnan(fhr)
    if ok.sum() < 60 * fs:
        return None
    duration_s = len(fhr) / fs

    b = float(np.nanmedian(fhr))
    for _ in range(5):  # mean of samples near the baseline, ignoring excursions
        sel = ok & (np.abs(fhr - b) <= 10)
        if sel.sum() == 0:
            break
        b = float(fhr[sel].mean())
    baseline = 5.0 * round(b / 5.0)

    sm = _smooth(fhr, int(3 * fs))
    above = np.nan_to_num(sm, nan=-1e9) > baseline
    below = np.nan_to_num(sm, nan=1e9) < baseline
    accels, decels = [], []
    for s, e in _runs(above):
        dur = (e - s) / fs
        rise = float(np.nanmax(fhr[s:e]) - baseline)
        if rise >= cfg["accel_min_rise_bpm"] and cfg["accel_min_dur_s"] <= dur < cfg["accel_max_dur_s"]:
            accels.append({"start_s": s / fs, "dur_s": dur, "rise_bpm": rise})
    for s, e in _runs(below):
        dur = (e - s) / fs
        drop = float(baseline - np.nanmin(fhr[s:e]))
        if drop >= cfg["decel_min_drop_bpm"] and dur >= cfg["decel_min_dur_s"]:
            decels.append({"start_s": s / fs, "dur_s": dur, "drop_bpm": drop,
                           "prolonged": dur > cfg["decel_prolonged_s"]})

    # variability: amplitude band per minute, outside accelerations/decelerations
    event = np.zeros(len(fhr), bool)
    for ev in accels + decels:
        a = int(ev["start_s"] * fs)
        event[a:a + int(ev["dur_s"] * fs)] = True
    step = int(60 * fs)
    bands = []
    for a in range(0, len(fhr) - step + 1, step):
        seg = fhr[a:a + step][~event[a:a + step]]
        seg = seg[~np.isnan(seg)]
        if len(seg) >= 30 * fs:
            bands.append(float(np.percentile(seg, 97.5) - np.percentile(seg, 2.5)))
    variability = float(np.median(bands)) if bands else float("nan")

    # 1-second means for short-term variability and the histogram
    n1 = int(len(fhr) // fs)
    sec = np.array([np.nanmean(fhr[int(i * fs):int((i + 1) * fs)]) if ok[int(i * fs):int((i + 1) * fs)].any()
                    else np.nan for i in range(n1)])
    stv = float(np.nanmean(np.abs(np.diff(sec)))) if n1 > 2 else float("nan")
    vals = fhr[ok]
    hist_vals = np.round(vals).astype(int)
    counts = np.bincount(hist_vals - hist_vals.min())
    mode = float(hist_vals.min() + int(np.argmax(counts)))

    n_prol = sum(d["prolonged"] for d in decels)
    uci_like = {
        "baseline value": baseline,
        "accelerations": len(accels) / duration_s,
        "light_decelerations": (len(decels) - n_prol) / duration_s,
        "prolongued_decelerations": n_prol / duration_s,
        "mean_value_of_short_term_variability": stv,
        "mean_value_of_long_term_variability": variability,
        "histogram_width": float(vals.max() - vals.min()),
        "histogram_min": float(vals.min()),
        "histogram_max": float(vals.max()),
        "histogram_mode": mode,
        "histogram_mean": float(vals.mean()),
        "histogram_median": float(np.median(vals)),
        "histogram_variance": float(vals.var()),
    }
    return {
        "duration_min": duration_s / 60.0,
        "signal_quality_pct": 100.0 * ok.mean(),
        "baseline_bpm": baseline,
        "variability_bpm": variability,
        "n_accelerations": len(accels),
        "n_decelerations": len(decels),
        "n_prolonged_decelerations": int(n_prol),
        "longest_deceleration_s": max([d["dur_s"] for d in decels], default=0.0),
        "accelerations": accels,
        "decelerations": decels,
        "uci_like": uci_like,
    }


def figo_check(feat: dict, cfg: dict):
    """Simplified FIGO 2015 classification -> (class, reasons).

    Contractions are not read from the photo, so repetitive late
    decelerations cannot be judged; any deceleration therefore prevents a
    'normal' result. Time conditions that need a longer strip (e.g. reduced
    variability for > 50 min) are not applied, so those cases stay 'suspicious'.
    """
    path, susp, notes = [], [], []
    b, v = feat["baseline_bpm"], feat["variability_bpm"]
    lo, hi = cfg["baseline_normal"]
    if b < cfg["baseline_pathological_below"]:
        path.append(f"baseline {b:.0f} bpm is below {cfg['baseline_pathological_below']:.0f} bpm")
    elif not lo <= b <= hi:
        susp.append(f"baseline {b:.0f} bpm is outside {lo:.0f}-{hi:.0f} bpm")
    vlo, vhi = cfg["variability_normal"]
    if np.isnan(v):
        susp.append("variability could not be measured")
    elif not vlo <= v <= vhi:
        susp.append(f"variability {v:.1f} bpm is outside {vlo:.0f}-{vhi:.0f} bpm")
    if feat["longest_deceleration_s"] > cfg["decel_pathological_s"]:
        path.append("a deceleration lasted more than 5 minutes")
    elif feat["n_decelerations"] > 0:
        susp.append(f"{feat['n_decelerations']} deceleration(s) seen; contractions are not read "
                    "from the photo, so the pattern needs a clinician")
    if feat["n_accelerations"] > 0:
        notes.append("accelerations present (a reassuring sign)")
    if feat["duration_min"] < 10:
        notes.append("strip shorter than 10 minutes, so the baseline is less reliable")
    if feat["signal_quality_pct"] < 80:
        notes.append(f"only {feat['signal_quality_pct']:.0f}% of the strip was readable")
    cls = "pathological" if path else ("suspicious" if susp else "normal")
    return cls, path + susp, notes
