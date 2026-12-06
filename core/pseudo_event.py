"""Pseudo-events from ordinary video (DVS-style), as in the DVS-Sperm and
sign-language apps: a pixel fires an ON/OFF event when its log brightness
changes by more than a threshold since that pixel's last event.
Used here to find the steadiest frames of an ultrasound sweep and to show
where motion happens.
"""
import numpy as np


def events_per_frame(frames_gray: list, threshold: float = 0.2, eps: float = 1.0):
    """Return (on_counts, off_counts, last_on_map, last_off_map)."""
    if not frames_gray:
        return np.array([]), np.array([]), None, None
    ref = np.log(frames_gray[0].astype(np.float32) + eps)
    on_counts, off_counts = [0], [0]
    on = off = np.zeros_like(ref, dtype=bool)
    for f in frames_gray[1:]:
        cur = np.log(f.astype(np.float32) + eps)
        diff = cur - ref
        on = diff >= threshold
        off = diff <= -threshold
        fired = on | off
        ref[fired] = cur[fired]
        on_counts.append(int(on.sum()))
        off_counts.append(int(off.sum()))
    return np.array(on_counts), np.array(off_counts), on, off


def event_image(on: np.ndarray, off: np.ndarray) -> np.ndarray:
    """Grey background, ON events white, OFF events black."""
    img = np.full(on.shape + (3,), 128, np.uint8)
    img[on] = 255
    img[off] = 0
    return img


def steadiest_frames(on_counts: np.ndarray, off_counts: np.ndarray, k: int = 5) -> list:
    """Indices of the k frames with the fewest events (least motion)."""
    total = on_counts + off_counts
    if len(total) <= 1:
        return [0]
    order = np.argsort(total[1:]) + 1  # frame 0 has no events by definition
    return sorted(order[:k].tolist())
