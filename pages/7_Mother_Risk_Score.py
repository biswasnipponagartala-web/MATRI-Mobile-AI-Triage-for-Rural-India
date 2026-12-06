import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st

import config
from core import models, ui

ui.page_setup("Mother's risk score")
ui.module_header(6)
st.write("Enter today's readings. The model was trained on the UCI Maternal Health Risk data.")

c1, c2, c3 = st.columns(3)
age = c1.number_input("Age (years)", 10, 70, 25)
sbp = c2.number_input("Systolic BP (mmHg)", 60, 220, 120)
dbp = c3.number_input("Diastolic BP (mmHg)", 40, 140, 80)
c4, c5, c6 = st.columns(3)
bs = c4.number_input("Blood sugar (mmol/L)", 2.0, 25.0, 7.0, 0.1)
temp = c5.number_input("Body temperature (°F)", 95.0, 105.0, 98.0, 0.1)
hr = c6.number_input("Heart rate (per minute)", 40, 160, 76)

values = [age, sbp, dbp, bs, temp, hr]
readings = dict(zip(config.MODELS["maternal_risk"]["inputs"], values))
vals = f"BP {sbp}/{dbp} mmHg; sugar {bs:.1f} mmol/L; temp {temp:.1f} °F; pulse {hr}/min; age {age}"

if models.available("maternal_risk"):
    probs = models.predict_tabular("maternal_risk", values)
    label = max(probs, key=probs.get)
    status = config.LABEL_STATUS["maternal_risk"].get(label)
    summary = f"{label} ({probs[label]:.0%})"
    st.bar_chart(probs)
    ui.status_badge(status, summary)
    ui.save_button("Mother's risk score", status, summary, readings, key="save_risk",
                   values=vals, note="Model trained on UCI Maternal Health Risk data")
else:
    ui.model_missing("maternal_risk")
    ui.save_button("Mother's readings", None, "Readings recorded (no model yet)", readings, key="save_risk",
                   values=vals, note="Readings only; risk model not added yet")

ui.footer()
