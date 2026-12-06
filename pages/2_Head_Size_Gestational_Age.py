import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st

import config
from core import ellipse_fit as ef
from core import imageio, models, triage, ui

ui.page_setup("Head size and gestational age")
ui.module_header(1)
st.write(
    "Upload an ultrasound image of the baby's head (the plane used for head "
    "circumference). The app fits an ellipse to the skull, measures the head "
    "circumference (HC) and estimates the weeks of pregnancy with Hadlock's formula."
)

up = st.file_uploader("Head ultrasound image", type=["png", "jpg", "jpeg"])
c1, c2 = st.columns(2)
mm_per_px = c1.number_input(
    "Pixel size (mm per pixel)", min_value=0.01, max_value=2.0, value=0.15, step=0.01,
    help="From the scanner's depth scale. For HC18 images use the 'pixel size' column of its CSV file.",
)
ga_dates = c2.number_input("Weeks of pregnancy by dates (0 = not known)", 0.0, 45.0, 0.0, 0.5)

if up is not None:
    img = imageio.load_image(up)
    mask = None
    if models.available("fetal_head"):
        mask = models.segment("fetal_head", img) == config.MODELS["fetal_head"]["classes"]["head"]
    else:
        ui.model_missing("fetal_head")
        mup = st.file_uploader(
            "Research mode: upload the head mask or the HC18 annotation (outline) PNG",
            type=["png", "jpg", "npy"], key="head_mask",
        )
        if mup is not None:
            mask = imageio.fill_outline(imageio.load_mask(mup))

    if mask is not None:
        e = ef.fit_ellipse(mask)
        if e is None:
            st.error("No head found in the mask.")
        else:
            hc_mm = ef.circumference_px(e) * mm_per_px
            ga = ef.hadlock_ga_weeks_from_hc(hc_mm)
            st.image(ef.draw_ellipse(img, e), caption="Fitted head ellipse", width="stretch")
            if ef.outline_brightness_ratio(img, e) < 1.3:
                st.warning("The green outline does not sit on the bright skull line. Check that the mask "
                           "belongs to this scan (for example, not the abdomen mask), or that the image is a "
                           "head scan.", icon=":material/warning:")
            m1, m2, m3 = st.columns(3)
            m1.metric("Head circumference", f"{hc_mm:.1f} mm")
            m2.metric("Weeks by head size (Hadlock)", f"{ga:.1f}")
            diff = None
            if ga_dates > 0:
                diff = ga - ga_dates
                m3.metric("Difference from dates", f"{diff:+.1f} weeks")
            lo, hi = ef.HADLOCK_VALID_WEEKS
            if not lo <= ga <= hi:
                st.warning(f"Hadlock's formula was made for {lo:.0f}-{hi:.0f} weeks; this estimate is outside that range.")
            status = triage.high_is_bad(
                abs(diff) if diff is not None else None,
                config.HC_GA_DIFF_YELLOW_WEEKS, config.HC_GA_DIFF_RED_WEEKS,
            )
            if diff is not None and status is None:
                st.caption("No colour yet: the referral threshold is not set in config.py (agree it with a clinician).")
            summary = f"HC {hc_mm:.0f} mm, about {ga:.1f} weeks" + (f" ({diff:+.1f} vs dates)" if diff is not None else "")
            ui.status_badge(status, summary)
            details = {"hc_mm": hc_mm, "ga_weeks_hadlock": ga, "ga_weeks_dates": ga_dates or "-"}
            ui.save_button("Head size", status, summary, details, key="save_head",
                           image=ef.draw_ellipse(img, e),
                           values=f"HC {hc_mm:.0f} mm; {ga:.1f} weeks by size"
                                  + (f"; {ga_dates:.1f} by dates" if ga_dates > 0 else ""),
                           note="Hadlock 1984 formula, valid 14-42 weeks")

ui.footer()
