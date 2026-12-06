import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import streamlit as st

import config
from core import ctg_digitize as ctg
from core import imageio, models, triage, ui

FIGO_STATUS = {"normal": "green", "suspicious": "yellow", "pathological": "red"}

ui.page_setup("CTG photo reader")
ui.module_header(5)
st.write(
    "Take a straight, well-lit photo of the paper CTG strip. Put the box around "
    "the **heart-rate graph only** (not the contraction graph below it), then "
    "enter the bpm values at the top and bottom of the box and how many "
    "minutes the box covers."
)

up = st.file_uploader("Photo of the CTG strip", type=["jpg", "jpeg", "png"])
if up is not None:
    img = imageio.load_image(up)
    h, w = img.shape[:2]
    cx = st.slider("Box: left to right (%)", 0, 100, (5, 95), key="ctg_x")
    cy = st.slider("Box: top to bottom (%)", 0, 100, (5, 50), key="ctg_y")
    box = ui.pct_box(h, w, cx, cy)
    c1, c2, c3, c4 = st.columns(4)
    bpm_top = c1.number_input("bpm at top edge", 30, 260, 210, 10)
    bpm_bottom = c2.number_input("bpm at bottom edge", 0, 200, 50, 10)
    minutes = c3.number_input("Minutes across the box", 1.0, 90.0, 10.0, 0.5,
                              help="At 1 cm/min, 1 cm = 1 minute; at 3 cm/min, 3 cm = 1 minute.")
    dark = c4.slider("Ink darkness cut-off", 30, 220, 110)

    ys, ink, crop = ctg.extract_trace(img, box, dark_max=dark)
    view = crop.copy()
    for x, y in enumerate(ys):
        if not np.isnan(y):
            view[max(int(y) - 1, 0):int(y) + 2, x] = (255, 0, 0)
    a, b = st.columns(2)
    a.image(view, caption="Curve found (red)", width="stretch")
    b.image(ink * 255, caption="Dark ink pixels", width="stretch")

    fs = config.CTG["resample_hz"]
    t, fhr = ctg.to_series(ys, crop.shape[0], bpm_top, bpm_bottom, minutes, fs)
    st.line_chart(pd.DataFrame({"FHR (bpm)": fhr}, index=pd.Index(t / 60.0, name="minutes")))

    feat = ctg.features(fhr, fs, config.CTG)
    if feat is None:
        st.warning("Less than one minute of curve could be read. Adjust the box or the ink cut-off.")
    else:
        m = st.columns(5)
        m[0].metric("Baseline (bpm)", f"{feat['baseline_bpm']:.0f}")
        m[1].metric("Variability (bpm)", f"{feat['variability_bpm']:.1f}")
        m[2].metric("Accelerations", feat["n_accelerations"])
        m[3].metric("Decelerations", feat["n_decelerations"])
        m[4].metric("Readable", f"{feat['signal_quality_pct']:.0f}%")

        figo_cls, reasons, notes = ctg.figo_check(feat, config.CTG)
        st.markdown(f"**Simplified FIGO 2015 check: {figo_cls}**")
        for r in reasons:
            st.write(f"- {r}")
        for n in notes:
            st.caption(f"• {n}")
        statuses = [FIGO_STATUS[figo_cls]]
        summary = f"FIGO check {figo_cls}; baseline {feat['baseline_bpm']:.0f} bpm"

        if models.available("ctg"):
            x = [feat["uci_like"][c] for c in ctg.UCI_LIKE_COLUMNS]
            probs = models.predict_tabular("ctg", x)
            label = max(probs, key=probs.get)
            statuses.append(config.LABEL_STATUS["ctg"].get(label))
            summary += f"; model: {label} ({probs[label]:.0%})"
            st.write({k: f"{v:.1%}" for k, v in probs.items()})
        else:
            ui.model_missing("ctg")
        status = triage.worst(statuses)
        ui.status_badge(status, summary)
        details = {k: v for k, v in feat.items() if isinstance(v, (int, float))}
        details["figo_check"] = figo_cls
        ui.save_button("CTG photo", status, summary, details, key="save_ctg", image=view,
                       values=f"Baseline {feat['baseline_bpm']:.0f} bpm; variability {feat['variability_bpm']:.1f} bpm; "
                              f"{feat['n_accelerations']} accel.; {feat['n_decelerations']} decel.",
                       note="FIGO 2015 normal: baseline 110-160 bpm, variability 5-25 bpm")

ui.footer()
