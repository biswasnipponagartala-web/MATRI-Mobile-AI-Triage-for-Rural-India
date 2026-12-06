import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import cv2
import numpy as np
import pandas as pd
import streamlit as st

import config
from core import ellipse_fit as ef
from core import imageio, models, pseudo_event, ui, video

ui.page_setup("Blind-sweep scan")
ui.module_header(2)
st.write(
    "The health worker moves a low-cost probe across the belly in a fixed "
    "pattern without looking at the screen. Upload the sweep video: the app "
    "finds the frames where the baby's abdomen is clear and measures the "
    "abdominal circumference (AC)."
)

up = st.file_uploader("Sweep video", type=["mp4", "avi", "mov", "mkv"])
c1, c2 = st.columns(2)
mm_orig = c1.number_input("Pixel size of the original video (mm per pixel)", 0.01, 2.0, 0.28, 0.01)
thr = c2.slider("Pseudo-event threshold (log brightness change)", 0.05, 0.5, 0.2, 0.05)

if up is not None:
    with st.spinner("Reading the video..."):
        frames, fps, scale = video.read_video(up)
    if not frames:
        st.error("Could not read this video. Try MP4.")
        st.stop()
    mm_px = mm_orig * scale
    gray = [imageio.to_gray(f) for f in frames]
    on, off, on_map, off_map = pseudo_event.events_per_frame(gray, thr)
    steady = pseudo_event.steadiest_frames(on, off, k=5)

    st.subheader("Motion from pseudo-events")
    st.line_chart(pd.DataFrame({"ON events": on, "OFF events": off}))
    st.caption(f"{len(frames)} frames read. Steadiest frames (fewest events): {steady}")

    chosen = steady[0]
    if models.available("sweep_frame"):
        with st.spinner("Scoring frames..."):
            scores = np.array([models.classify("sweep_frame", f)["optimal"] for f in frames])
        chosen = int(np.argmax(scores))
        st.line_chart(pd.DataFrame({"P(optimal abdomen frame)": scores}))
    else:
        ui.model_missing("sweep_frame")

    idx = st.slider("Frame to measure", 0, len(frames) - 1, int(chosen))
    frame = frames[idx]
    a, b = st.columns(2)
    a.image(frame, caption=f"Frame {idx}", width="stretch")
    if idx > 0:
        _, _, on_i, off_i = pseudo_event.events_per_frame(gray[idx - 1:idx + 1], thr)
        b.image(pseudo_event.event_image(on_i, off_i), caption="Pseudo-events at this frame",
                width="stretch")

    mask = None
    if models.available("sweep_abdomen"):
        mask = models.segment("sweep_abdomen", frame) == config.MODELS["sweep_abdomen"]["classes"]["abdomen"]
    else:
        ui.model_missing("sweep_abdomen")
        mup = st.file_uploader("Research mode: upload the abdomen mask for this frame",
                               type=["png", "jpg", "npy"], key="ac_mask")
        if mup is not None:
            m = imageio.fill_outline(imageio.load_mask(mup))
            mask = cv2.resize(m, (frame.shape[1], frame.shape[0]), interpolation=cv2.INTER_NEAREST) > 0

    if mask is not None:
        e = ef.fit_ellipse(mask)
        if e is None:
            st.error("No abdomen found in this frame.")
        else:
            ac_mm = ef.circumference_px(e) * mm_px
            st.image(ef.draw_ellipse(frame, e), caption="Fitted abdomen ellipse", width="stretch")
            st.metric("Abdominal circumference", f"{ac_mm:.1f} mm")
            st.caption("Compare AC with the growth chart for the weeks of pregnancy; "
                       "a colour will be added once the cut-off is agreed with a clinician.")
            summary = f"AC {ac_mm:.0f} mm (frame {idx})"
            ui.status_badge(None, summary)
            ui.save_button("Blind sweep (AC)", None, summary, {"ac_mm": ac_mm, "frame": idx}, key="save_ac",
                           image=ef.draw_ellipse(frame, e), values=f"AC {ac_mm:.0f} mm (frame {idx})",
                           note="Compare with the growth chart for the weeks of pregnancy")

ui.footer()
