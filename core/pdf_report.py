"""Diagnostic-centre style PDF report of one visit (A4, made in memory).

Layout: saffron header with both logos on every page, patient box, overall
result banner, results table (finding, values, reference, colour), result
images, advice, colour key, signature lines and a disclaimer footer with
"Page x of y". Nothing is written to disk.
"""
import datetime as dt
import io
import pathlib
import secrets

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

import config
from core.triage import worst

ROOT = pathlib.Path(__file__).resolve().parents[1]
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

SAFFRON = colors.HexColor("#ff9933")
SAFFRON_LIGHT = colors.HexColor("#ffb35c")
DEEP = colors.HexColor("#e2600b")
MAROON = colors.HexColor("#551803")
CREAM = colors.HexColor("#fff3e2")
LINE = colors.HexColor("#f4d2a8")
INK = colors.HexColor("#2a1405")
STATUS_FILL = {k: colors.HexColor(v) for k, v in config.STATUS_COLOR.items()}
STATUS_WORD = {"green": "ROUTINE", "yellow": "RECHECK SOON", "red": "REFER NOW", None: "NOT ASSESSED"}
ADVICE = {
    "green": "All results look normal. Continue routine antenatal check-ups.",
    "yellow": "Some checks need a repeat or a test. Follow the advice for each test below.",
    "red": "Go to the nearest PHC / CHC today and show this report to the medical officer.",
    None: "Not enough results for a colour. Measurements are listed for the doctor.",
}
GENERIC_TEST_ADVICE = {
    "yellow": "Repeat this check, or get the suggested test, soon.",
    "red": "Go to the PHC / CHC today and show this report to the medical officer.",
}
IMAGE_NOTES = {
    "Anaemia (eye photo)": "Green box: inner eyelid measured. Blue box: white of the eye, used to correct the colour.",
    "Head size": "Fitted head outline used for head circumference.",
    "Blind sweep (AC)": "Chosen frame and abdomen outline.",
    "Labour progress": "Pubic bone and baby's head outlines used for the angle of progression.",
    "CTG photo": "Heart-rate curve traced from the paper strip.",
}

S = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9, leading=11.5, textColor=INK),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=7.5, leading=9.5, textColor=colors.HexColor("#6b4a30")),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.3, leading=10.2, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=8.5, leading=10.4, textColor=INK),
    "head": ParagraphStyle("head", fontName="Helvetica-Bold", fontSize=8.5, leading=10.4, textColor=colors.white),
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=MAROON, alignment=TA_CENTER),
    "sec": ParagraphStyle("sec", fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=colors.white),
    "cap": ParagraphStyle("cap", fontName="Helvetica", fontSize=8, leading=10, textColor=INK, alignment=TA_CENTER),
}


# ------------------------------------------------------- page decoration ---
def _logo(c, path, x, y, size):
    p = ROOT / path
    c.setFillColor(colors.white)
    c.roundRect(x, y, size, size, 3 * mm, stroke=0, fill=1)
    if p.exists():
        pad = 1.6 * mm
        c.drawImage(str(p), x + pad, y + pad, size - 2 * pad, size - 2 * pad,
                    preserveAspectRatio=True, anchor="c", mask="auto")


def _watermark(c, text):
    W, H = A4
    c.saveState()
    c.setFillColor(colors.HexColor("#e2600b"))
    c.setFillAlpha(0.09)
    c.setFont("Helvetica-Bold", 64)
    c.translate(W / 2, H / 2 - 20 * mm)
    c.rotate(35)
    c.drawCentredString(0, 0, text)
    c.restoreState()


def _decorate(c, doc):
    W, H = A4
    if getattr(doc, "watermark", ""):
        _watermark(c, doc.watermark)
    band = 36 * mm
    c.saveState()
    path = c.beginPath()
    path.rect(0, H - band, W, band)
    c.clipPath(path, stroke=0, fill=0)
    c.linearGradient(0, H, W, H - band, (SAFFRON_LIGHT, SAFFRON, DEEP), (0, .45, 1), extend=True)
    c.restoreState()
    # faint heartbeat line
    c.saveState()
    c.setStrokeColor(colors.Color(1, 1, 1, alpha=.35))
    c.setLineWidth(.8)
    y0 = H - band / 2 - 2 * mm
    pts = [(0, 0), (40, 0), (44, 6), (48, -8), (52, 0), (120, 0), (124, 10), (129, -12), (133, 0), (210, 0)]
    p = c.beginPath()
    p.moveTo(pts[0][0] * mm, y0)
    for x, dy in pts[1:]:
        p.lineTo(x * mm, y0 + dy * mm * .45)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()
    logos = config.LOGO_FILES
    _logo(c, logos[0], 12 * mm, H - band + 4 * mm, 26 * mm)
    if len(logos) > 1:
        _logo(c, logos[1], W - 38 * mm, H - band + 4 * mm, 26 * mm)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 27)
    c.drawCentredString(W / 2, H - 14 * mm, config.APP_NAME)
    c.setFillColor(MAROON)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(W / 2, H - 20 * mm, config.APP_FULL_NAME.upper())
    c.setFont("Helvetica", 8)
    c.drawCentredString(W / 2, H - 25 * mm, "Pregnancy screening report · Indian Institute of Technology Kharagpur")
    c.setFont("Helvetica-Bold", 6.4)
    c.drawCentredString(W / 2, H - 31 * mm, config.SUPERVISION_LINE)
    c.setFillColor(MAROON)
    c.rect(0, H - band - 6 * mm, W, 6 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#ffd9ad"))
    c.setFont("Helvetica-Bold", 7.5)
    c.drawCentredString(W / 2, H - band - 4 * mm, "   ".join(config.TAGLINE_BAND.upper()))
    # footer
    c.setStrokeColor(SAFFRON)
    c.setLineWidth(1.2)
    c.line(14 * mm, 17 * mm, W - 14 * mm, 17 * mm)
    c.setFillColor(colors.HexColor("#6b4a30"))
    c.setFont("Helvetica", 7)
    c.drawString(14 * mm, 12.5 * mm, "Screening report from a research prototype, not a diagnosis. "
                                     "Results must be confirmed by a doctor.")
    c.drawString(14 * mm, 9 * mm, "MATRI never determines or shows the sex of the baby (PCPNDT Act). "
                                  "No image or patient data is stored on the server.")
    c.setFont("Helvetica-Bold", 7)
    c.drawRightString(W - 14 * mm, 9 * mm, f"Report {doc.report_no}")


class NumberedCanvas(rl_canvas.Canvas):
    """Adds 'Page x of y' after all pages are known."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        n = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            self.setFont("Helvetica-Bold", 7)
            self.setFillColor(colors.HexColor("#6b4a30"))
            self.drawRightString(A4[0] - 14 * mm, 12.5 * mm, f"Page {self._pageNumber} of {n}")
            super().showPage()
        super().save()


# --------------------------------------------------------------- blocks ---
def _section(title):
    t = Table([[Paragraph(title, S["sec"])]], colWidths=[182 * mm], rowHeights=[8 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DEEP),
        ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [2 * mm, 2 * mm, 2 * mm, 2 * mm]),
    ]))
    return [Spacer(1, 4 * mm), t, Spacer(1, 2.5 * mm)]


def _patient_table(p, report_no, when):
    def v(x):
        return Paragraph(str(x) if x not in (None, "", 0, 0.0) else "-", S["cellb"])
    lab = lambda x: Paragraph(x, S["cell"])
    weeks = p.get("weeks")
    weeks = "-" if not weeks else (f"{weeks:.1f} weeks" if isinstance(weeks, (int, float)) else str(weeks))
    age = p.get("age")
    age = "-" if not age else (str(age) if "year" in str(age) else f"{age} years")
    rows = [
        [lab("Name"), v(p.get("name")), lab("Report no."), v(report_no)],
        [lab("Age"), v(age), lab("Date and time"), v(when.strftime("%d %b %Y, %I:%M %p IST"))],
        [lab("Weeks of pregnancy (by dates)"), v(weeks), lab("Visit ID"), v(p.get("visit_id"))],
        [lab("Village / sub-centre"), v(p.get("village")), lab("Screened by (ASHA / ANM)"), v(p.get("worker"))],
    ]
    t = Table(rows, colWidths=[36 * mm, 55 * mm, 36 * mm, 55 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), CREAM), ("BACKGROUND", (2, 0), (2, -1), CREAM),
        ("GRID", (0, 0), (-1, -1), .6, LINE), ("BOX", (0, 0), (-1, -1), 1, SAFFRON),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def _overall(status):
    ink = colors.HexColor("#3a2600") if status == "yellow" else colors.white
    st_big = ParagraphStyle("ob", fontName="Helvetica-Bold", fontSize=16, leading=19, textColor=ink)
    st_small = ParagraphStyle("os", fontName="Helvetica", fontSize=9.5, leading=12, textColor=ink)
    t = Table([[Paragraph(f"OVERALL RESULT: {STATUS_WORD[status]}", st_big)],
               [Paragraph(ADVICE[status], st_small)]], colWidths=[182 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), STATUS_FILL[status]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5 * mm), ("TOPPADDING", (0, 0), (0, 0), 4),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("ROUNDEDCORNERS", [2.5 * mm, 2.5 * mm, 2.5 * mm, 2.5 * mm]),
    ]))
    return t


def _results_table(results):
    head = ["No.", "Test", "Finding", "Measured values", "Reference / note", "Result"]
    rows = [[Paragraph(h, S["head"]) for h in head]]
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), MAROON),
        ("GRID", (0, 0), (-1, -1), .6, LINE), ("BOX", (0, 0), (-1, -1), 1, SAFFRON),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i, (name, r) in enumerate(results.items(), start=1):
        s = r["status"]
        ink = "#3a2600" if s == "yellow" else "#ffffff"
        res = Paragraph(f'<font color="{ink}"><b>{STATUS_WORD[s]}</b></font>',
                        ParagraphStyle("r", parent=S["cell"], alignment=TA_CENTER))
        rows.append([Paragraph(str(i), S["cell"]), Paragraph(name, S["cellb"]),
                     Paragraph(r.get("summary") or "-", S["cell"]),
                     Paragraph(r.get("values") or "-", S["cell"]),
                     Paragraph(r.get("note") or "-", S["small"]), res])
        style.append(("BACKGROUND", (5, i), (5, i), STATUS_FILL[s]))
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (4, i), colors.HexColor("#fffaf3")))
    t = Table(rows, colWidths=[11 * mm, 30 * mm, 36 * mm, 41 * mm, 39 * mm, 25 * mm], repeatRows=1)
    t.setStyle(TableStyle(style))
    return t


def _image_flowable(png: bytes, max_w=82 * mm, max_h=56 * mm):
    im = PILImage.open(io.BytesIO(png))
    w, h = im.size
    k = min(max_w / w, max_h / h)
    return Image(io.BytesIO(png), width=w * k, height=h * k)


def _image_cell(name, png):
    note = IMAGE_NOTES.get(name, "")
    cap = f"<b>{name}</b>" + (f"<br/><font size=7 color='#6b4a30'>{note}</font>" if note else "")
    inner = Table([[_image_flowable(png)], [Paragraph(cap, S["cap"])]], colWidths=[86 * mm])
    inner.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), .8, LINE), ("BACKGROUND", (0, 1), (-1, 1), CREAM),
        ("TOPPADDING", (0, 0), (-1, 0), 2 * mm), ("BOTTOMPADDING", (0, 0), (-1, 0), 2 * mm),
        ("TOPPADDING", (0, 1), (-1, 1), 3), ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
        ("ROUNDEDCORNERS", [2 * mm, 2 * mm, 2 * mm, 2 * mm]),
    ]))
    return inner


def _images(results):
    items = [(name, r["image"]) for name, r in results.items() if r.get("image")]
    if not items:
        return []
    cells = [_image_cell(name, png) for name, png in items]
    flow = []
    for k in range(0, len(cells), 2):
        pair = cells[k:k + 2] + ([""] if len(cells[k:k + 2]) == 1 else [])
        row = Table([pair], colWidths=[91 * mm, 91 * mm])
        row.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm)]))
        flow.append(row)
    return [KeepTogether(_section("RESULT IMAGES") + flow[:1])] + flow[1:]


def _advice(results, overall):
    lines = [f"<b>Overall:</b> {ADVICE[overall]}"]
    for name, r in results.items():
        if r["status"] in ("yellow", "red"):
            tip = config.TEST_ADVICE.get(name, {}).get(r["status"]) or GENERIC_TEST_ADVICE[r["status"]]
            lines.append(f"<b>{name}:</b> {tip}")
    paras = [Paragraph("&bull;&nbsp; " + l, ParagraphStyle("adv", parent=S["body"], spaceAfter=2)) for l in lines]
    return [KeepTogether(_section("ADVICE") + paras)]


def _colour_key():
    key = Table([[Paragraph(f'<font color="{"#3a2600" if s == "yellow" else "#ffffff"}"><b>{STATUS_WORD[s]}</b></font>',
                            ParagraphStyle("k", parent=S["cell"], alignment=TA_CENTER)) for s in ("green", "yellow", "red")],
                 [Paragraph(t, ParagraphStyle("kt", parent=S["small"], alignment=TA_CENTER)) for t in
                  ("All looks normal", "Check again soon (see advice)", "Go to the PHC / CHC now")]],
                colWidths=[60.6 * mm] * 3)
    key.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), STATUS_FILL["green"]), ("BACKGROUND", (1, 0), (1, 0), STATUS_FILL["yellow"]),
        ("BACKGROUND", (2, 0), (2, 0), STATUS_FILL["red"]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return [KeepTogether(_section("COLOUR KEY") + [key])]


def _signatures():
    sig = Table([["", "", ""],
                 [Paragraph("<b>Screened by</b> (ASHA / ANM)<br/>Name, signature and date", S["small"]), "",
                  Paragraph("<b>Reviewed by</b> (Medical Officer)<br/>Name, signature and date", S["small"])]],
                colWidths=[80 * mm, 22 * mm, 80 * mm], rowHeights=[16 * mm, None])
    sig.setStyle(TableStyle([("LINEBELOW", (0, 0), (0, 0), .8, INK), ("LINEBELOW", (2, 0), (2, 0), .8, INK)]))
    return [Spacer(1, 4 * mm), KeepTogether([sig])]


# ---------------------------------------------------------------- build ---
def build_pdf(results: dict, patient: dict, watermark: str = ""):
    """Return (pdf_bytes, report_no). Give watermark="SAMPLE" for demo reports."""
    when = dt.datetime.now(IST)
    report_no = f"MATRI-{when:%Y%m%d-%H%M}-{secrets.token_hex(2).upper()}"
    buf = io.BytesIO()
    doc = BaseDocTemplate(buf, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=48 * mm,
                          bottomMargin=22 * mm, title=f"{config.APP_NAME} screening report {report_no}",
                          author=config.APP_NAME, subject="Pregnancy screening report")
    doc.report_no = report_no
    doc.watermark = watermark
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=_decorate)])

    overall = worst(r["status"] for r in results.values())
    story = [Paragraph("PREGNANCY SCREENING REPORT", S["title"]), Spacer(1, 3 * mm),
             _patient_table(patient, report_no, when), Spacer(1, 4 * mm), _overall(overall)]
    story += _section("SCREENING RESULTS") + [_results_table(results)]
    story += _advice(results, overall)
    story += _colour_key()
    story += _images(results)
    story += _signatures()
    doc.build(story, canvasmaker=NumberedCanvas)
    return buf.getvalue(), report_no
