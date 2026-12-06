import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st

import config
from core import pdf_report, triage, ui, voice

ui.page_setup("Visit report")
ui.module_header(7)

results = st.session_state.get("results", {})

ui.section("PATIENT DETAILS", "mother")
st.caption("Used only to print on the PDF. Nothing is saved on the server. Please type names in English letters.")
c1, c2, c3 = st.columns(3)
name = c1.text_input("Name (optional)")
age = c2.number_input("Age (years, 0 = not given)", 0, 70, 0)
weeks = c3.number_input("Weeks of pregnancy by dates (0 = not known)", 0.0, 45.0, 0.0, 0.5)
c4, c5, c6 = st.columns(3)
village = c4.text_input("Village / sub-centre")
worker = c5.text_input("Screened by (ASHA / ANM)")
visit_id = c6.text_input("Visit ID")

if not results:
    st.info("No results yet. Open a module from the menu, then press 'Add to today's visit report'.")
else:
    overall = triage.worst(r["status"] for r in results.values())
    ui.section("TODAY'S RESULTS", "list")
    ui.status_badge(overall, f"Overall result from {len(results)} check(s). " + ui.STATUS_ADVICE[overall])
    rows = "".join(
        f'<tr><td style="padding:8px 10px;font-weight:700">{k}</td><td style="padding:8px 10px">{v["summary"]}</td>'
        f'<td style="padding:8px 10px;text-align:center"><span style="background:{config.STATUS_COLOR.get(v["status"])};'
        f'color:{"#3a2600" if v["status"] == "yellow" else "white"};padding:4px 12px;border-radius:999px;font-weight:700">'
        f'{config.STATUS_TEXT.get(v["status"])}</span></td></tr>'
        for k, v in results.items())
    st.markdown(
        '<div class="mt-box"><table style="width:100%;border-collapse:collapse">'
        '<tr style="background:#551803;color:white"><th style="padding:8px 10px;text-align:left">Check</th>'
        '<th style="padding:8px 10px;text-align:left">Finding</th><th style="padding:8px 10px">Result</th></tr>'
        f'{rows}</table></div>',
        unsafe_allow_html=True,
    )

    ui.section("REPORT AND VOICE", "pdf")
    patient = {"name": name, "age": age, "weeks": weeks, "village": village, "worker": worker, "visit_id": visit_id}
    pdf_bytes, report_no = pdf_report.build_pdf(results, patient)
    st.download_button("Download PDF report", pdf_bytes, file_name=f"{report_no}.pdf", mime="application/pdf",
                       type="primary", icon=":material/picture_as_pdf:", width="stretch")

    lang = st.selectbox("Speak the result in", list(voice.LANGS))
    code = voice.LANGS[lang]
    st.write(voice.message(overall, code))
    if st.button("Play", icon=":material/volume_up:"):
        audio = voice.speak(overall, code)
        if audio:
            st.audio(audio, format="audio/mp3")
        else:
            st.warning("Voice needs the gTTS package and an internet connection.")

    if st.button("Start a new visit (clear results)", icon=":material/restart_alt:"):
        st.session_state["results"] = {}
        st.rerun()

ui.footer()
