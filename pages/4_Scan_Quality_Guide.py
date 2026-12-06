import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st

from core import imageio, models, ui

ui.page_setup("Scan-quality guide")
ui.module_header(3)
st.write(
    "Upload any ultrasound frame. The app says which standard view it shows, "
    "so the health worker knows whether to keep the probe still or move it."
)

GUIDANCE = {
    "Fetal abdomen": "Abdomen view: good for measuring the abdominal circumference.",
    "Fetal brain": "Head/brain view: good for measuring the head circumference.",
    "Fetal femur": "Thigh-bone view: good for measuring femur length.",
    "Fetal thorax": "Chest view: the heart can be checked here by a trained person.",
    "Maternal cervix": "Mother's cervix view: used to check cervix length (trained person needed).",
    "Other": "Not a standard view. Move the probe slowly and try again.",
}
CONFIDENT = 0.6

up = st.file_uploader("Ultrasound frame", type=["png", "jpg", "jpeg"])
if up is not None:
    img = imageio.load_image(up)
    st.image(img, width="stretch")
    if models.available("fetal_plane"):
        probs = models.classify("fetal_plane", img)
        label = max(probs, key=probs.get)
        p = probs[label]
        if p >= CONFIDENT:
            st.success(f"**{label}** ({p:.0%}). {GUIDANCE[label]}")
        else:
            st.warning(f"Not sure (best guess {label}, {p:.0%}). Hold the probe steady and try again.")
        st.bar_chart(probs)
        ui.save_button("Scan-quality guide", None, f"{label} ({p:.0%})", {"view": label, "confidence": p},
                       key="save_plane", image=img, values=f"{label} ({p:.0%})",
                       note="Which standard view the frame shows")
    else:
        ui.model_missing("fetal_plane")

ui.footer()
