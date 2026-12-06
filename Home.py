"""MATRI home page. Run with:  streamlit run Home.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import streamlit as st

import config
from core import models, ui
from core.icons import svg

ui.page_setup("Home", hero="full")

# ---------------------------------------------------------------- our idea
ui.section("OUR IDEA", "bulb")
st.markdown(
    '<div class="mt-box">'
    '<div style="font-size:24px;font-weight:700;color:#551803;text-align:center;margin-bottom:14px">'
    'A phone app that helps village health workers '
    '<span style="color:#c2500c">spot danger early</span> in pregnancy.</div>'
    '<div class="mt-flow">'
    f'<div class="f"><div class="fi">{svg("phone")}</div>Take a photo or a scan</div><div class="ar">→</div>'
    f'<div class="f"><div class="fi">{svg("chip")}</div>MATRI checks it</div><div class="ar">→</div>'
    f'<div class="f"><div class="fi">{svg("lights")}</div>One clear colour</div><div class="ar">→</div>'
    f'<div class="f"><div class="fi">{svg("pdf")}</div>PDF report, like a lab</div></div>'
    '<div class="mt-pill" style="background:#1e8e3e"><span></span>GREEN · All looks normal</div>'
    '<div class="mt-pill" style="background:#f2a900;color:#3a2600"><span></span>YELLOW · Check again soon</div>'
    '<div class="mt-pill" style="background:#d93025"><span></span>RED · Go to the PHC / CHC now</div>'
    '</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------- what MATRI checks
ui.section("WHAT MATRI CHECKS", "list")
for row in (config.MODULES_UI[:4], config.MODULES_UI[4:]):
    cols = st.columns(4)
    for col, (page, name, question, colour, ic) in zip(cols, row):
        i = config.MODULES_UI.index((page, name, question, colour, ic))
        with col:
            st.markdown(
                f'<div class="mt-card" style="--c:{colour}"><div class="ic">{svg(ic)}'
                f'<span class="n">{i + 1}</span></div><div class="t">{name}</div>'
                f'<div class="q">{question}</div></div>',
                unsafe_allow_html=True,
            )
            st.page_link(page, label="Open", icon=":material/arrow_forward:", width="stretch")

# ------------------------------------------------------------ how it works
ui.section("HOW IT WORKS", "gear")
steps = [("#1f6fd0", "Take a photo or a scan"), ("#e8590c", "AI finds the eyelid, head or bone"),
         ("#0e9a8a", "Simple maths measures it"), ("#d6336c", "Colour, voice and a PDF report")]
st.markdown(
    '<div class="mt-box"><div class="mt-steps">'
    + "".join(f'<div class="s"><div class="n" style="background:{c}">{k + 1}</div>{t}</div>'
              for k, (c, t) in enumerate(steps))
    + '</div></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------- safe by design
ui.section("SAFE BY DESIGN", "shield")
chips = [("doctor", "A helper, not a doctor"), ("nosex", "Never shows the baby’s sex (PCPNDT Act)"),
         ("lock", "No photos are stored on the server")]
st.markdown(
    '<div class="mt-chips">'
    + "".join(f'<div class="mt-chip"><span class="ci">{svg(i)}</span>{t}</div>' for i, t in chips)
    + '</div>',
    unsafe_allow_html=True,
)

with st.expander("For researchers: which models are added"):
    keys = ["anaemia", "fetal_head", "sweep_frame", "sweep_abdomen", "fetal_plane", "labour_seg", "ctg", "maternal_risk"]
    st.dataframe(
        [{"Model": k, "File": config.MODELS[k]["file"],
          "Status": "ready" if models.available(k) else "not added yet"} for k in keys],
        hide_index=True, width="stretch",
    )

ui.footer()
