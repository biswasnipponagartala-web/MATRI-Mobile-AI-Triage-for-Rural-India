"""Look and shared parts of every page: saffron theme, hero banner with the
two IIT KGP logos, module headers, result cards, footer and result storage."""
import base64
import io
import pathlib

import numpy as np
import streamlit as st
from PIL import Image

import config
from core.icons import svg

ROOT = pathlib.Path(__file__).resolve().parents[1]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800;900&family=Noto+Sans+Bengali:wght@600&family=Noto+Sans+Devanagari:wght@600&display=swap');
html, body, .stApp, .stMarkdown, button, input, textarea, select, label {
  font-family: 'Poppins', 'Noto Sans Devanagari', 'Noto Sans Bengali', sans-serif; }
.stApp { background: #fff3e2; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { background: linear-gradient(90deg, #ff9933, #e2600b); }
.block-container { padding-top: 1.4rem; max-width: 1180px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #ffb35c 0%, #ff8c1a 45%, #d9530b 100%); }
[data-testid="stSidebar"] a span, [data-testid="stSidebar"] p { color: #fff !important; font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.28); border-radius: 10px; }
h1, h2, h3 { color: #551803 !important; font-weight: 800 !important; }
.stButton > button, .stDownloadButton > button { border-radius: 999px; font-weight: 700; border: 2px solid #ff9933; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
  background: linear-gradient(90deg, #f57c00, #e2600b); border: none; color: white;
  box-shadow: 0 4px 12px rgba(226,96,11,.35); }
[data-testid="stMetric"] { background: white; border-radius: 16px; padding: 12px 16px;
  box-shadow: 0 3px 10px rgba(140,60,0,.12); border-top: 5px solid #ff9933; }
[data-testid="stMetricValue"] { color: #c2500c; font-weight: 800; }
[data-testid="stFileUploaderDropzone"] { background: #fffaf3; border: 2px dashed #ff9933; border-radius: 16px; }
[data-testid="stPageLink"] a, [data-testid="stPageLink-NavLink"] { background: white; border: 2px solid #ffb35c;
  border-radius: 999px; justify-content: center; }
[data-testid="stImage"] img { border-radius: 14px; }

.mt-hero { position: relative; overflow: hidden; border-radius: 24px; padding: 22px 26px; display: flex;
  align-items: center; gap: 22px; box-shadow: 0 10px 28px rgba(200,80,0,.28);
  background: radial-gradient(circle at 50% 25%, #ffc27a 0%, #ff9f3d 40%, #f2780f 82%, #e2650a 100%); }
.mt-hero .beat { position: absolute; inset: 0; width: 100%; height: 100%; opacity: .3; }
.mt-logo { flex: none; width: 118px; height: 118px; background: white; border-radius: 22px; display: flex;
  align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(110,40,0,.3); z-index: 1; }
.mt-logo img { width: 96px; height: 96px; object-fit: contain; }
.mt-center { flex: 1; text-align: center; z-index: 1; }
.mt-title { font-size: 92px; font-weight: 900; color: white; letter-spacing: 8px; line-height: 1;
  text-shadow: 0 5px 0 rgba(130,45,0,.4); }
.mt-indic { color: white; font-size: 23px; font-weight: 600; margin-top: 4px; }
.mt-indic i { font-family: 'Poppins'; font-weight: 400; font-size: 17px; }
.mt-expand { font-size: 26px; font-weight: 700; color: #551803; }
.mt-expand b { color: white; font-weight: 900; text-shadow: 0 2px 0 rgba(120,40,0,.45); }
.mt-by { color: #551803; font-weight: 500; font-size: 15px; margin-top: 6px; }
.mt-sup { color: #3d0f00; font-weight: 800; font-size: 15.5px; }
.mt-tag { margin-top: 10px; background: #551803; color: #ffd9ad; border-radius: 12px; text-align: center;
  padding: 9px 10px; font-weight: 600; letter-spacing: 5px; font-size: 14px; }
.mt-mini { display: flex; align-items: center; gap: 14px; border-radius: 18px; padding: 10px 16px;
  background: linear-gradient(100deg, #ffb35c, #ff8c1a 50%, #e2600b); box-shadow: 0 6px 18px rgba(200,80,0,.25); }
.mt-mini img { height: 54px; width: 54px; background: white; border-radius: 12px; padding: 4px; object-fit: contain; }
.mt-mini .t { font-size: 36px; font-weight: 900; color: white; letter-spacing: 4px; line-height: 1;
  text-shadow: 0 3px 0 rgba(130,45,0,.4); }
.mt-mini .s { color: #551803; font-weight: 700; font-size: 14px; }
.mt-mini .u { color: #3d0f00; font-size: 12.5px; font-weight: 600; }
.mt-mod { display: flex; align-items: center; gap: 16px; background: white; border-radius: 18px; padding: 14px 18px;
  margin: 16px 0 10px; box-shadow: 0 3px 12px rgba(140,60,0,.12); border-left: 10px solid var(--c); }
.mt-mod .ic, .mt-card .ic { width: 58px; height: 58px; border-radius: 50%; background: var(--c); color: white;
  padding: 12px; flex: none; position: relative; }
.mt-mod .n, .mt-card .n { position: absolute; right: -4px; top: -4px; width: 22px; height: 22px; border-radius: 50%;
  background: white; color: #2a1405; font-size: 12px; font-weight: 800; display: flex; align-items: center;
  justify-content: center; box-shadow: 0 1px 3px rgba(0,0,0,.3); }
.mt-mod .t { font-size: 26px; font-weight: 800; color: var(--c); line-height: 1.1; }
.mt-mod .q { font-size: 16px; color: #5a3a20; }
.mt-sec { display: flex; align-items: center; gap: 10px; color: white; font-weight: 800; font-size: 22px;
  border-radius: 14px; padding: 8px 14px; margin: 26px 0 12px;
  background: linear-gradient(90deg, #6b2205, #c4520c 70%, #f08a24); }
.mt-sec .bi { width: 34px; height: 34px; background: white; border-radius: 50%; padding: 6px; color: #c2500c; display: inline-flex; }
.mt-card { background: white; border-radius: 18px; padding: 16px 12px 12px; text-align: center; min-height: 168px;
  box-shadow: 0 3px 12px rgba(140,60,0,.12); border-top: 6px solid var(--c); margin-bottom: 6px; }
.mt-card .ic { margin: 0 auto 8px; }
.mt-card .t { font-weight: 800; font-size: 19px; color: var(--c); }
.mt-card .q { font-size: 14px; color: #5a3a20; line-height: 1.3; }
.mt-box { background: white; border-radius: 18px; padding: 18px 20px; box-shadow: 0 3px 12px rgba(140,60,0,.12); }
.mt-flow { display: flex; align-items: center; justify-content: space-around; text-align: center; flex-wrap: wrap; gap: 10px; }
.mt-flow .f { width: 112px; font-size: 14px; font-weight: 600; color: #2a1405; }
.mt-flow .fi { width: 64px; height: 64px; border-radius: 50%; background: #fff0dc; border: 3px solid #f4d2a8;
  padding: 16px; color: #c2500c; margin: 0 auto 6px; }
.mt-flow .ar { font-size: 26px; color: #ff9933; font-weight: 800; }
.mt-pill { border-radius: 999px; padding: 10px 18px; color: white; font-weight: 700; font-size: 18px; margin-top: 8px;
  display: flex; align-items: center; gap: 12px; }
.mt-pill span { width: 24px; height: 24px; border-radius: 50%; background: white; display: inline-block; }
.mt-steps { display: flex; justify-content: space-around; text-align: center; flex-wrap: wrap; gap: 10px; }
.mt-steps .s { width: 200px; font-weight: 600; }
.mt-steps .n { width: 50px; height: 50px; border-radius: 50%; color: white; font-weight: 800; font-size: 24px;
  display: flex; align-items: center; justify-content: center; margin: 0 auto 6px; }
.mt-chips { display: flex; gap: 12px; flex-wrap: wrap; }
.mt-chip { flex: 1; min-width: 200px; display: flex; align-items: center; gap: 10px; background: #eef8f0;
  border: 2px solid #bfe3c8; border-radius: 14px; padding: 12px 14px; font-weight: 600; color: #164d2a; }
.mt-chip .ci { width: 34px; height: 34px; color: #1e8e3e; flex: none; }
.mt-res { border-radius: 18px; padding: 14px 20px; display: flex; align-items: center; gap: 14px; margin: 12px 0;
  box-shadow: 0 4px 14px rgba(0,0,0,.12); }
.mt-res .dot { width: 30px; height: 30px; border-radius: 50%; background: white; flex: none; }
.mt-res .big { font-size: 24px; font-weight: 900; line-height: 1.1; }
.mt-res .note { font-size: 15px; }
.mt-foot { margin-top: 30px; background: #551803; color: #fde9d4; border-radius: 16px; padding: 14px 18px; font-size: 13px; }
.mt-foot b { color: #ffb35c; }
.mt-end { text-align: center; letter-spacing: 6px; color: #ffd9ad; font-weight: 700; font-size: 13px; margin-top: 8px; }
@media (max-width: 760px) {
  .mt-hero { flex-wrap: wrap; justify-content: center; padding: 16px; }
  .mt-logo { width: 72px; height: 72px; border-radius: 14px; } .mt-logo img { width: 58px; height: 58px; }
  .mt-center { order: 3; flex-basis: 100%; }
  .mt-title { font-size: 56px; letter-spacing: 4px; } .mt-expand { font-size: 18px; }
  .mt-tag { letter-spacing: 2px; font-size: 11px; } .mt-mini .t { font-size: 28px; }
}
</style>
"""

BEAT = ('<svg class="beat" viewBox="0 0 388 100" preserveAspectRatio="none">'
        '<path d="M0,55 L60,55 L68,55 L72,43 L77,67 L82,55 L150,55 L156,55 L160,35 L166,75 L171,55 L240,55 '
        'L246,55 L250,45 L255,65 L259,55 L330,55 L336,55 L340,41 L345,69 L350,55 L388,55" fill="none" '
        'stroke="white" stroke-width="1"/></svg>')


def _html(s: str) -> None:
    st.markdown(s, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _logo_uri(path: str) -> str:
    p = ROOT / path
    if not p.exists():
        return ""
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def _logos():
    return [u for u in (_logo_uri(p) for p in config.LOGO_FILES) if u]


def page_setup(title: str, hero: str = "mini") -> None:
    """Call once at the top of every page. hero = 'full' (home) or 'mini'."""
    st.set_page_config(page_title=f"{title} | {config.APP_NAME}", page_icon="🩺", layout="wide")
    _html(CSS)
    full_hero() if hero == "full" else mini_hero()


def full_hero() -> None:
    logos = _logos()
    left = f'<div class="mt-logo"><img src="{logos[0]}"></div>' if logos else ""
    right = f'<div class="mt-logo"><img src="{logos[1]}"></div>' if len(logos) > 1 else ""
    initials = "".join(f"<b>{w[0]}</b>{w[1:]} " if w[0] in "MATRI" and w not in ("for",) else f"{w} "
                       for w in config.APP_FULL_NAME.split())
    _html(
        f'<div class="mt-hero">{BEAT}{left}<div class="mt-center">'
        f'<div class="mt-title">{config.APP_NAME}</div>'
        f'<div class="mt-indic">{config.INDIC_NAME} &nbsp;<i>(“mother”)</i></div>'
        f'<div class="mt-expand">{initials.strip()}</div>'
        f'<div class="mt-by">{config.DEVELOPER_LINE.replace("Developed by ", "")}</div>'
        f'<div class="mt-sup">{config.SUPERVISION_LINE}</div></div>{right}</div>'
        f'<div class="mt-tag">{config.TAGLINE_BAND}</div>'
    )


def mini_hero() -> None:
    logos = "".join(f'<img src="{u}">' for u in _logos())
    _html(
        f'<div class="mt-mini">{logos}<div><div class="t">{config.APP_NAME}</div>'
        f'<div class="s">{config.APP_FULL_NAME}</div>'
        f'<div class="u">{config.SUPERVISION_LINE}</div></div></div>'
    )


def module_header(i: int) -> None:
    """Coloured title card for module i (0-based index into config.MODULES_UI)."""
    _, name, question, colour, ic = config.MODULES_UI[i]
    _html(
        f'<div class="mt-mod" style="--c:{colour}"><div class="ic">{svg(ic)}<span class="n">{i + 1}</span></div>'
        f'<div><div class="t">{name}</div><div class="q">{question}</div></div></div>'
    )


def section(title: str, icon: str) -> None:
    _html(f'<div class="mt-sec"><span class="bi">{svg(icon)}</span>{title}</div>')


def footer() -> None:
    _html(
        f'<div class="mt-foot"><b>RESEARCH TEAM</b> · {config.DEVELOPER_LINE.replace("Developed by ", "")}<br>'
        f'<b>SUPERVISOR</b> · {config.SUPERVISION_LINE.replace("Under the supervision of ", "")}<br>'
        f'<span style="opacity:.85">{config.DISCLAIMER}</span>'
        f'<div class="mt-end">EVERY MOTHER MATTERS · {config.APP_NAME} · IIT KHARAGPUR</div></div>'
    )


STATUS_ADVICE = {
    "green": "All looks normal. Continue routine check-ups.",
    "yellow": "Check again soon, or get a test within a week.",
    "red": "Go to the nearest PHC / CHC now with the report.",
    None: "No colour yet: the measurement is shown above.",
}


def status_badge(status, note: str = "") -> None:
    colour = config.STATUS_COLOR.get(status, config.STATUS_COLOR[None])
    text = config.STATUS_TEXT.get(status, config.STATUS_TEXT[None]).upper()
    ink = "#3a2600" if status == "yellow" else "white"
    _html(
        f'<div class="mt-res" style="background:{colour};color:{ink}"><span class="dot"></span>'
        f'<div><div class="big">{text}</div><div class="note">{note or STATUS_ADVICE.get(status, "")}</div></div></div>'
    )


def model_missing(key: str) -> None:
    spec = config.MODELS[key]
    st.info(
        f"Model not added yet: put **{spec['file']}** in the app (train it on "
        f"Kaggle with {spec['dataset']}). Until then this page shows the "
        "measurements only, without a screening colour."
    )


def _thumb_png(img) -> bytes:
    if img is None:
        return b""
    im = Image.fromarray(np.asarray(img).astype(np.uint8))
    im.thumbnail((900, 900))
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def save_result(module: str, status, summary: str, details: dict, image=None,
                values: str = "", note: str = "") -> None:
    """Keep a module's result for today's visit (in this browser session only)."""
    results = st.session_state.setdefault("results", {})
    results[module] = {"status": status, "summary": summary, "details": details,
                       "values": values, "note": note, "image": _thumb_png(image)}


def save_button(module: str, status, summary: str, details: dict, key: str,
                image=None, values: str = "", note: str = "") -> None:
    if st.button("Add to today's visit report", key=key, type="primary", icon=":material/add_circle:"):
        save_result(module, status, summary, details, image, values, note)
        st.success("Added. Open **Visit report** in the menu to download the PDF.")


def pct_box(h: int, w: int, xr: tuple, yr: tuple) -> tuple:
    """Turn slider percentages into a pixel box (x0, y0, x1, y1)."""
    x0, x1 = int(w * xr[0] / 100), int(w * xr[1] / 100)
    y0, y1 = int(h * yr[0] / 100), int(h * yr[1] / 100)
    return x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)
