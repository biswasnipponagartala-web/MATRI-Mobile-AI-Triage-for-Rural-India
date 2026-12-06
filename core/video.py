"""Reading an uploaded video into frames."""
import os
import tempfile

import cv2
import numpy as np


def read_video(uploaded, max_frames: int = 240, max_width: int = 512):
    """Return (frames_rgb, fps, scale).

    Frames are sampled evenly up to max_frames and shrunk to max_width.
    scale = original width / new width, so a pixel size measured on the
    original video must be multiplied by scale for the returned frames.
    """
    suffix = os.path.splitext(getattr(uploaded, "name", "v.mp4"))[1] or ".mp4"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(uploaded.getvalue())
        path = tmp.name
    try:
        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
        frames = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            frames.append(fr)
        cap.release()
    finally:
        os.remove(path)  # nothing is kept on the server
    if not frames:
        return [], fps, 1.0
    idx = np.linspace(0, len(frames) - 1, min(max_frames, len(frames))).round().astype(int)
    out, scale = [], 1.0
    for i in idx:
        fr = cv2.cvtColor(frames[i], cv2.COLOR_BGR2RGB)
        h, w = fr.shape[:2]
        if w > max_width:
            scale = w / max_width
            fr = cv2.resize(fr, (max_width, int(round(h / scale))), interpolation=cv2.INTER_AREA)
        out.append(fr)
    eff_fps = fps * len(out) / len(frames) if fps else 0.0
    return out, eff_fps, scale
