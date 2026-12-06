import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st

import config
from core import anaemia, imageio, models, ui

ui.page_setup("Anaemia from eye photo")
ui.module_header(0)
st.write(
    "Gently pull the lower eyelid down and take a photo in daylight, without "
    "flash. Then place the two boxes: one on the **inner eyelid** (pink/red "
    "part) and one on the **white of the eye**."
)

up = st.file_uploader("Eye photo", type=["jpg", "jpeg", "png"])
DEFAULT_BOXES = {"cx": (30, 70), "cy": (60, 85), "wx": (10, 25), "wy": (35, 50)}
for k, v in DEFAULT_BOXES.items():
    st.session_state.setdefault(k, v)
if up is not None:
    img = imageio.load_image(up)
    h, w = img.shape[:2]
    photo_id = f"{getattr(up, 'name', '')}-{len(up.getvalue())}"
    if st.session_state.get("eye_photo_id") != photo_id:      # new photo: place the boxes for the worker
        st.session_state["eye_photo_id"] = photo_id
        guess = anaemia.auto_boxes(img)
        st.session_state["eye_auto"] = guess is not None
        st.session_state.update(guess or DEFAULT_BOXES)
    if st.session_state.get("eye_auto"):
        st.info("The boxes were placed automatically. Check them on the picture and move them if needed.",
                icon=":material/auto_fix_high:")
    else:
        st.warning("Could not find the eyelid and the white of the eye by itself. Please place the boxes.",
                   icon=":material/touch_app:")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Inner eyelid box** (green)")
        cx = st.slider("Left to right (%)", 0, 100, key="cx")
        cy = st.slider("Top to bottom (%)", 0, 100, key="cy")
    with c2:
        st.markdown("**White of the eye box** (blue)")
        use_white = st.checkbox("Correct the colour using the white of the eye", value=True)
        wx = st.slider("Left to right (%)", 0, 100, key="wx")
        wy = st.slider("Top to bottom (%)", 0, 100, key="wy")
    conj_box = ui.pct_box(h, w, cx, cy)
    white_box = ui.pct_box(h, w, wx, wy)
    boxes = [(conj_box, (0, 200, 0))] + ([(white_box, (0, 120, 255))] if use_white else [])
    st.image(anaemia.draw_boxes(img, boxes), caption="Check the boxes", width="stretch")

    work = anaemia.white_balance(img, white_box) if use_white else img
    feats = anaemia.conjunctiva_features(work, conj_box)
    m1, m2, m3 = st.columns(3)
    m1.metric("Redness (a*)", f"{feats['a_star_mean']:.1f}")
    m2.metric("Erythema index", f"{feats['erythema_index']:.1f}")
    m3.metric("Red fraction", f"{feats['red_fraction']:.3f}")
    st.caption("Lower values mean a paler eyelid. The model below makes the decision.")
    for msg in anaemia.box_checks(img, white_box if use_white else None, feats):
        st.warning(msg, icon=":material/warning:")

    status, summary = None, "Colour features measured; no model yet"
    if models.available("anaemia"):
        probs = models.classify("anaemia", anaemia.crop(work, conj_box))
        label = max(probs, key=probs.get)
        status = config.LABEL_STATUS["anaemia"].get(label)
        summary = f"{label.replace('_', ' ')} ({probs[label]:.0%})"
        st.write({k: f"{v:.1%}" for k, v in probs.items()})
        if label == "anaemic":
            st.write("Advise a haemoglobin test at the sub-centre or PHC.")
    else:
        ui.model_missing("anaemia")
    ui.status_badge(status, summary)
    ui.save_button("Anaemia (eye photo)", status, summary, feats, key="save_anaemia",
                   image=anaemia.draw_boxes(img, boxes),
                   values=f"Redness a* {feats['a_star_mean']:.1f}; erythema index {feats['erythema_index']:.1f}",
                   note="Screening from eyelid colour; confirm with a haemoglobin test")

ui.footer()
