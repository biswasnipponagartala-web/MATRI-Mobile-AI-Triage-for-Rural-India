import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np
import streamlit as st

import config
from core import aop_angle, imageio, models, triage, ui

ui.page_setup("Labour progress")
ui.module_header(4)
st.write(
    "Upload a transperineal ultrasound image taken during labour. The app finds "
    "the mother's pubic bone and the baby's head, then measures the **angle of "
    "progression (AoP)** and the **head-symphysis distance (HSD)**. A small "
    "angle means the head has not come down much."
)

up = st.file_uploader("Labour ultrasound image", type=["png", "jpg", "jpeg"])
mm_per_px = st.number_input("Pixel size (mm per pixel)", 0.01, 2.0, 0.30, 0.01,
                            help="The IUGC video dataset uses 0.30 mm per pixel at 512 x 512.")
cls = config.MODELS["labour_seg"]["classes"]

if up is not None:
    img = imageio.load_image(up)
    labels = None
    if models.available("labour_seg"):
        labels = models.segment("labour_seg", img)
    else:
        ui.model_missing("labour_seg")
        mup = st.file_uploader(
            "Research mode: upload the label mask (1 = pubic symphysis, 2 = fetal head)",
            type=["png", "npy"], key="psfh_mask",
        )
        if mup is not None:
            labels = imageio.load_mask(mup)
            if st.checkbox("Swap the two labels (if the bone and head look reversed)"):
                labels = np.where(labels == 1, 2, np.where(labels == 2, 1, labels)).astype(np.uint8)

    if labels is not None:
        res = aop_angle.aop_hsd(labels, cls["pubic_symphysis"], cls["fetal_head"], mm_per_px)
        if not res["ok"]:
            st.error(res["reason"])
        else:
            st.image(aop_angle.draw(img, res), width="stretch",
                     caption="Yellow: pubic symphysis. Blue: fetal head. Red: AoP lines. Green: HSD.")
            if res["p2_inside_head"]:
                st.warning("The end of the pubic bone lies inside the head outline; check the segmentation.")
            m1, m2 = st.columns(2)
            m1.metric("Angle of progression", f"{res['aop_deg']:.1f}°")
            m2.metric("Head-symphysis distance", f"{res['hsd_mm']:.1f} mm")
            status = triage.low_is_bad(res["aop_deg"], config.AOP_YELLOW_BELOW_DEG, config.AOP_RED_BELOW_DEG)
            if status is None:
                st.caption("No colour yet: set the AoP cut-offs in config.py with a clinician.")
            summary = f"AoP {res['aop_deg']:.0f}°, HSD {res['hsd_mm']:.0f} mm"
            ui.status_badge(status, summary)
            ui.save_button("Labour progress", status, summary,
                           {"aop_deg": res["aop_deg"], "hsd_mm": res["hsd_mm"]}, key="save_aop",
                           image=aop_angle.draw(img, res),
                           values=f"AoP {res['aop_deg']:.1f}°; HSD {res['hsd_mm']:.1f} mm",
                           note="IUGC 2024 landmark rules; cut-offs set by a clinician")

ui.footer()
