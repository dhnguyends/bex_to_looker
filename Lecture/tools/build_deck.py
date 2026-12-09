"""Build the 75-minute lecture deck: From BEx to LookML (python-pptx)."""
import re
import sys
import uuid

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu

OUT = sys.argv[1]

# ---------------- palette & fonts ----------------
INK = RGBColor(0x1F, 0x1B, 0x3A)
VIOLET = RGBColor(0x5B, 0x3F, 0xD1)
VIOLET_SOFT = RGBColor(0xEE, 0xEA, 0xFB)
AMBER = RGBColor(0xB8, 0x6E, 0x00)
AMBER_SOFT = RGBColor(0xFD, 0xF1, 0xDE)
TEAL = RGBColor(0x1F, 0x8A, 0x78)
TEAL_SOFT = RGBColor(0xE3, 0xF4, 0xF0)
TEXT = RGBColor(0x26, 0x26, 0x3A)
MUTED = RGBColor(0x5B, 0x5B, 0x6E)
LINE = RGBColor(0xD9, 0xD5, 0xEA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CODE_BG = RGBColor(0xF5, 0xF4, 0xFA)
HEAD, BODY, MONO = "Arial", "Calibri", "Courier New"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]

# ---------------- theme: colors, fonts, name ----------------
theme_part = prs.slide_master.part.part_related_by(RT.THEME)
xml = theme_part.blob.decode("utf-8")
scheme = {"dk1": "000000", "lt1": "FFFFFF", "dk2": "1F1B3A", "lt2": "EEEAFB", "accent1": "5B3FD1",
          "accent2": "1F8A78", "accent3": "B86E00", "accent4": "8C7AE6", "accent5": "5B5B6E", "accent6": "C2410C",
          "hlink": "5B3FD1", "folHlink": "3E2A99"}
for k, v in scheme.items():
    if k in ("dk1", "lt1"):
        continue
    xml = re.sub(rf"<a:{k}>.*?</a:{k}>", f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>', xml, flags=re.S)
xml = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + HEAD, xml)
xml = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + BODY, xml)
xml = re.sub(r'(<a:theme [^>]*name=")[^"]*', r"\g<1>BEx to LookML", xml, count=1)
xml = re.sub(r'(<a:clrScheme name=")[^"]*', r"\g<1>BEx to LookML", xml, count=1)
theme_part._blob = xml.encode("utf-8")

# ---------------- helpers ----------------
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")
SLIDES = []          # (slide, section)
FOOTER = "From BEx to LookML"


def runs(p, text, size, color=TEXT, bold=False, font=BODY, italic=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        r = p.add_run()
        if part.startswith("**"):
            r.text, b = part[2:-2], True
        elif part.startswith("`"):
            r.text, b = part[1:-1], bold
        else:
            r.text, b = part, bold
        f = r.font
        f.size, f.bold, f.italic = Pt(size), b, italic
        f.color.rgb = color
        f.name = MONO if part.startswith("`") else font


def bulletize(p, level=0, char="•", color=None):
    pPr = p._p.get_or_add_pPr()
    mar = 228600 + level * 228600
    pPr.set("marL", str(mar)); pPr.set("indent", str(-228600))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    if color is not None:
        buClr = etree.SubElement(pPr, qn("a:buClr"))
        c = etree.SubElement(buClr, qn("a:srgbClr")); c.set("val", str(color))
    buFont = etree.SubElement(pPr, qn("a:buFont")); buFont.set("typeface", "Arial")
    bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", char)


def text(slide, x, y, w, h, content, size=16, color=TEXT, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, bullets=False, space_after=6, line_spacing=None, name=None, margin=0.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    items = content if isinstance(content, list) else [content]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        runs(p, item, size, color, bold, font)
        if bullets:
            bulletize(p, color=VIOLET)
    return tb


def box(slide, x, y, w, h, fill=VIOLET_SOFT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(1)
    s.shadow.inherit = False
    st = s._element.find(qn("p:style"))  # drop theme style refs (LibreOffice draws its shadow)
    if st is not None:
        s._element.remove(st)
    s.text_frame.text = ""
    return s


def shape_text(s, content, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
               margin=0.12, font=BODY, space_after=4):
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Inches(margin))
    for side in ("margin_top", "margin_bottom"):
        setattr(tf, side, Inches(min(margin, 0.08)))
    items = content if isinstance(content, list) else [content]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            runs(p, item[0], item[1], item[2] if len(item) > 2 else color, item[3] if len(item) > 3 else bold, font)
        else:
            runs(p, item, size, color, bold, font)
    return s


def circle_num(slide, x, y, n, d=0.5, fill=VIOLET, color=WHITE, size=16):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    shape_text(c, str(n), size=size, color=color, bold=True, align=PP_ALIGN.CENTER, margin=0.0, font=HEAD)
    return c


def code(slide, x, y, w, h, src, size=12, name="Code"):
    s = box(slide, x, y, w, h, fill=CODE_BG, line=LINE, radius=0.04, name=name)
    tf = s.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.18)
    tf.margin_top = tf.margin_bottom = Inches(0.12)
    for i, line in enumerate(src.strip("\n").split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(0)
        r = p.add_run(); r.text = line if line else " "
        r.font.name, r.font.size = MONO, Pt(size)
        is_comment = line.strip().startswith(("#", "--"))
        r.font.color.rgb = MUTED if is_comment else RGBColor(0x2A, 0x22, 0x55)
    return s


def arrow(slide, x, y, w, h, fill=VIOLET, name="Arrow"):
    a = box(slide, x, y, w, h, fill=fill, shape=MSO_SHAPE.RIGHT_ARROW, name=name)
    return a


def line(slide, x1, y1, x2, y2, color=LINE, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    return c


def table(slide, x, y, widths, rows, size=13, header_fill=INK, row_h=0.42, highlight=None, name="Table"):
    nrows, ncols = len(rows), len(rows[0])
    gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * nrows))
    gf.name = name
    t = gf.table
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)
    for ri, row in enumerate(rows):
        t.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.1)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = header_fill
            elif highlight and ri in highlight:
                cell.fill.fore_color.rgb = highlight[ri]
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 else RGBColor(0xF7, 0xF6, 0xFC)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.space_after = Pt(0)
            runs(p, val, size, WHITE if ri == 0 else TEXT, bold=(ri == 0))
    return gf


def new_slide(title, kicker=None, section=None, dark=False, notes=""):
    s = prs.slides.add_slide(TITLE_ONLY)
    SLIDES.append((s, section))
    n = len(SLIDES)
    if dark:
        bg = s.background.fill; bg.solid(); bg.fore_color.rgb = INK
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.62), Inches(12.1), Inches(0.85)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = title
    r.font.name, r.font.size, r.font.bold = HEAD, Pt(30), True
    r.font.color.rgb = WHITE if dark else INK
    if kicker:
        text(s, 0.6, 0.3, 10, 0.3, kicker.upper(), size=11, color=RGBColor(0xB9, 0xAE, 0xF5) if dark else VIOLET,
             bold=True, font=HEAD, name="Kicker")
    if n > 1:
        text(s, 0.6, 7.02, 6, 0.3, FOOTER, size=10, color=RGBColor(0x9A, 0x96, 0xB8) if dark else MUTED, name="Footer")
        text(s, 11.73, 7.02, 1.0, 0.3, str(n), size=10, color=RGBColor(0x9A, 0x96, 0xB8) if dark else MUTED,
             align=PP_ALIGN.RIGHT, name="Slide number")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, h, value, label, fill, color, vsize=40, lsize=14):
    b = box(slide, x, y, w, h, fill=fill, radius=0.06)
    shape_text(b, [(value, vsize, color, True), (label, lsize, TEXT, False)], anchor=MSO_ANCHOR.MIDDLE,
               margin=0.25, font=BODY)
    return b


def style_chart(chart, size=12):
    chart.font.size = Pt(size)
    chart.font.name = BODY
    chart.font.color.rgb = MUTED


# =====================================================================================
# 1 · TITLE
# =====================================================================================
S = "Opening"
s = new_slide("From BEx to LookML", dark=True, section=S, notes=(
    "[0:00, 1 min] Welcome. Today: how to rebuild what SAP BW gave you for free, a trusted semantic layer, on "
    "Google Cloud with Looker. Everything I show you can be reproduced on your laptop: the lab database is "
    "deterministic, so your numbers will match mine to the cent."))
s.shapes.title.top = Inches(2.35)
s.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(54)
text(s, 0.6, 1.75, 10, 0.4, "BUSINESS INTELLIGENCE ON GOOGLE CLOUD", size=14, color=RGBColor(0xB9, 0xAE, 0xF5),
     bold=True, font=HEAD)
text(s, 0.6, 3.45, 11, 0.6, "Building a trusted semantic layer on Google Cloud", size=26,
     color=RGBColor(0xDD, 0xD8, 0xF5))
for i, chip in enumerate(["SAP BW / BEx", "BigQuery", "LookML", "Looker"]):
    c = box(s, 0.6 + i * 2.25, 4.65, 2.05, 0.55, fill=RGBColor(0x34, 0x2D, 0x63), radius=0.5)
    shape_text(c, chip, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
for i in range(3):
    a = arrow(s, 2.7 + i * 2.25, 4.83, 0.12, 0.2, fill=RGBColor(0xB9, 0xAE, 0xF5))
text(s, 0.6, 6.3, 11, 0.4, "75-minute lecture  ·  in-class exercise  ·  12-exercise lab in DuckDB and Apache Superset",
     size=14, color=RGBColor(0xB9, 0xAE, 0xF5))

# =====================================================================================
# 2 · HOOK
# =====================================================================================
s = new_slide("Same question, two answers", kicker="Opening", section=S, notes=(
    "[0:01, 2 min] Ask the room: what did we spend on shipping? Two analysts, same warehouse, both valid SQL. "
    "Ask for guesses, by show of hands: data quality problem? filter? join? Do not give the answer. It comes at "
    "minute 25, in the exercise. Point: nothing errored. The wrong number looks exactly as credible as the right one."))
text(s, 0.6, 1.55, 12, 0.5, "“What did we spend on shipping for booked orders?”  Same warehouse, both queries are valid SQL.",
     size=18, color=MUTED)
stat(s, 0.6, 2.35, 5.8, 3.1, "224,229", "Analyst A: summed the order headers", TEAL_SOFT, TEAL, vsize=66, lsize=18)
stat(s, 6.93, 2.35, 5.8, 3.1, "560,729", "Analyst B: summed after joining the order lines", AMBER_SOFT, AMBER, vsize=66, lsize=18)
text(s, 0.6, 5.85, 12.1, 0.8, "**2.5× apart. No error message.** Which one is right, and why? You will find out yourself at minute 25.",
     size=20, color=INK)

# =====================================================================================
# 3 · OBJECTIVES
# =====================================================================================
s = new_slide("By the end of this session you can", kicker="Opening", section=S, notes=(
    "[0:03, 1 min] Read the five verbs: explain, map, diagnose and fix, choose, describe. Each block ends with something "
    "you can reproduce in the lab. Laptops: have DuckDB ready for minute 25."))
objs = [("Explain", "why a semantic layer exists and where Looker, Looker Studio and Looker Reports fit on Google Cloud"),
        ("Map", "SAP BW / BEx objects to their Looker equivalents, including what has no equivalent"),
        ("Diagnose and fix", "a fanout error, and explain how primary keys enable symmetric aggregates"),
        ("Choose", "the pattern for RKF, CKF, exception aggregation, hierarchies, stock and currency"),
        ("Describe", "how security, performance design and reconciliation tests make the layer production-ready")]
for i, (verb, rest) in enumerate(objs):
    y = 1.7 + i * 1.0
    circle_num(s, 0.6, y, i + 1, d=0.6, size=18)
    text(s, 1.45, y + 0.08, 11.2, 0.6, f"**{verb}** {rest}", size=19, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================================
# 4 · AGENDA
# =====================================================================================
s = new_slide("75 minutes, six blocks, one hands-on exercise", kicker="Opening", section=S, notes=(
    "[0:04, 1 min] Walk the timeline. The amber block is the in-class exercise inside Block 3. "
    "Questions are welcome at any time; there is a 5-minute wrap-up at the end."))
blocks = [("Opening", 5, "0:00"), ("1 · Semantic layer", 10, "0:05"), ("2 · Concept map", 10, "0:15"),
          ("3 · LookML & fanout", 15, "0:25"), ("4 · Hard BEx constructs", 15, "0:40"),
          ("5 · Operating", 10, "0:55"), ("6 · Migration|& AI", 5, "1:05"), ("Wrap-up", 5, "1:10")]
x0, W = 0.6, 12.1
scale = W / 75
x = x0
for i, (name, mins, start) in enumerate(blocks):
    w = mins * scale
    fill = VIOLET if i % 2 else RGBColor(0x7E, 0x66, 0xE0)
    b = box(s, x + 0.03, 2.3, w - 0.06, 0.9, fill=fill, radius=0.12)
    shape_text(b, f"{mins}′", size=16, color=WHITE, bold=True, align=PP_ALIGN.CENTER, margin=0.02)
    text(s, x + 0.03, 1.85, w, 0.35, start, size=12, color=MUTED)
    text(s, x + 0.03, 3.35, w - 0.06, 0.9, name.split("|"), size=13 if mins > 5 else 12, color=INK, bold=True, space_after=0)
    x += w
ex_x = x0 + 30 * scale
b = box(s, ex_x + 0.6, 4.35, 8 * scale * 1.0 + 0.9, 0.5, fill=AMBER_SOFT, radius=0.3)
shape_text(b, "In-class exercise: 8 min", size=13, color=AMBER, bold=True, align=PP_ALIGN.CENTER, margin=0.02)
line(s, ex_x + 1.15, 3.2, ex_x + 1.15, 4.35, color=AMBER, width=2)
text(s, 0.6, 5.35, 12.1, 1.2, ["Every block ends with a number you can reproduce in the lab database.",
                               "Lab kit: DuckDB plays BigQuery, SQL views play LookML explores, Apache Superset plays Looker / Looker Studio."],
     size=16, color=MUTED, bullets=True)

# =====================================================================================
# 5 · SEMANTIC LAYER
# =====================================================================================
S = "1 · Why a semantic layer"
s = new_slide("Define the business once, for every consumer", kicker="Block 1 · Why a semantic layer", section=S, notes=(
    "[0:05, 3 min] A semantic layer holds definitions (what revenue, booked, active customer mean), join paths and "
    "access rules, once, between the warehouse and every consumer. BW had one built in: InfoObjects, InfoProviders, "
    "BEx. BigQuery has none by default, so without one every tool and analyst re-implements the definitions, and "
    "you get Analyst A and Analyst B. Looker's semantic layer is code: LookML, versioned in Git."))
src = ["order_items", "orders", "customers", "products", "fx_rates"]
text(s, 0.6, 1.6, 3, 0.35, "BigQuery tables", size=14, color=MUTED, bold=True)
for i, t_ in enumerate(src):
    b = box(s, 0.6, 2.05 + i * 0.78, 2.7, 0.62, fill=WHITE, line=LINE, radius=0.15)
    shape_text(b, f"`{t_}`", size=14, align=PP_ALIGN.CENTER)
arrow(s, 3.5, 3.6, 0.7, 0.5)
core = box(s, 4.4, 1.95, 4.5, 4.1, fill=VIOLET, radius=0.06)
shape_text(core, [("Semantic layer (LookML)", 22, WHITE, True), ("", 8, WHITE), ("Business definitions", 17, WHITE),
                  ("Join paths and grain", 17, WHITE), ("Access rules", 17, WHITE), ("Tests and version control", 17, WHITE)],
           align=PP_ALIGN.CENTER)
arrow(s, 9.1, 3.6, 0.7, 0.5)
text(s, 10.0, 1.6, 3, 0.35, "Consumers", size=14, color=MUTED, bold=True)
for i, t_ in enumerate(["Dashboards", "Google Sheets", "Studio / Reports", "Embedded apps", "AI agents"]):
    b = box(s, 10.0, 2.05 + i * 0.78, 2.7, 0.62, fill=VIOLET_SOFT, radius=0.15)
    shape_text(b, t_, size=14, align=PP_ALIGN.CENTER, color=INK, bold=True)
text(s, 0.6, 6.25, 12.1, 0.5, "SAP BW had this built in (InfoObjects, InfoProviders, BEx). **BigQuery has none by default.**",
     size=16, color=INK)

# =====================================================================================
# 6 · PRODUCT FAMILY
# =====================================================================================
s = new_slide("The Looker family: know which one has the model", kicker="Block 1 · Why a semantic layer", section=S, notes=(
    "[0:08, 3 min] Most common beginner confusion. Looker (Google Cloud core) is the governed platform with LookML. "
    "Looker Studio is self-service reporting with no semantic layer of its own, unless it connects to a Looker "
    "model; Studio Pro licences come at no cost to Looker users. Looker Reports brings Studio-style authoring inside "
    "Looker on governed models. Conversational Analytics lets users ask questions in natural language against "
    "governed Explores; it is generally available and has an API. Check availability per edition."))
cards = [("Looker (Google Cloud core)", "The governed BI platform, provisioned in a GCP project", "LookML semantic layer", True),
         ("Looker Studio / Studio Pro", "Self-service reports and dashboards; Pro included for Looker users", "None, unless connected to a Looker model", False),
         ("Looker Reports", "Studio-style report authoring inside Looker, with Gemini", "Uses Looker models", True),
         ("Conversational Analytics", "Natural-language questions over governed Explores; GA, with an API", "Uses Looker models", True)]
for i, (name, desc, model, has) in enumerate(cards):
    x = 0.6 + i * 3.1
    b = box(s, x, 1.7, 2.85, 4.55, fill=VIOLET_SOFT if has else WHITE, line=None if has else LINE, radius=0.05)
    text(s, x + 0.22, 1.9, 2.45, 1.0, name, size=18, bold=True, color=INK, font=HEAD)
    text(s, x + 0.22, 3.0, 2.45, 1.8, desc, size=15, color=TEXT)
    chip = box(s, x + 0.22, 5.05, 2.45, 0.95, fill=TEAL if has else AMBER_SOFT, radius=0.15)
    shape_text(chip, [("Semantic layer", 11, WHITE if has else AMBER, True), (model, 13, WHITE if has else AMBER, False)],
               align=PP_ALIGN.LEFT, margin=0.14)
text(s, 0.6, 6.45, 12.1, 0.4, "Governed definitions live in LookML. Every surface that reuses them inherits the same numbers.",
     size=15, color=MUTED)

# =====================================================================================
# 7 · ARCHITECTURE
# =====================================================================================
s = new_slide("Target architecture: SAP to BigQuery to Looker", kicker="Block 1 · Why a semantic layer", section=S, notes=(
    "[0:11, 4 min] Left to right. Extraction options: SAP BDC Connect for BigQuery is zero-copy sharing with SAP "
    "Business Data Cloud; Cortex Framework v7 provides SAP data models in BigQuery, orchestrated with Dataform; the "
    "BigQuery Connector for SAP replicates via SLT; Datasphere replication flows. BigQuery holds curated star schemas. "
    "Looker stores no data: it generates SQL at query time and caches. Check for understanding: where is the data "
    "read from when a tile runs? From BigQuery, or Looker's cache if a fresh result exists."))
cols = [("SAP sources", ["ECC / S/4HANA", "BW / BW/4HANA", "Business Data Cloud"], WHITE),
        ("Extraction", ["BDC Connect (zero-copy)", "Cortex Framework v7", "BigQuery Connector for SAP", "Datasphere replication"], WHITE),
        ("BigQuery", ["Raw → curated star schemas", "Dataform = process chains", "Partitioning, clustering"], VIOLET_SOFT),
        ("Looker", ["LookML in Git", "Explores, Looks, dashboards", "IAM + roles + attributes"], VIOLET_SOFT),
        ("Consumers", ["Dashboards, schedules", "Connected Sheets", "Studio / Reports, embed", "Conversational Analytics"], WHITE)]
cw, gap = 2.18, 0.3
for i, (head, items, fill) in enumerate(cols):
    x = 0.6 + i * (cw + gap)
    hb = box(s, x, 1.7, cw, 0.6, fill=INK if fill == VIOLET_SOFT else VIOLET, radius=0.15)
    shape_text(hb, head, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    b = box(s, x, 2.45, cw, 3.2, fill=fill, line=None if fill == VIOLET_SOFT else LINE, radius=0.05)
    shape_text(b, items, size=13, anchor=MSO_ANCHOR.TOP, margin=0.16, space_after=9)
    if i < 4:
        arrow(s, x + cw + 0.03, 3.85, 0.24, 0.36)
c = box(s, 0.6, 5.95, 12.1, 0.8, fill=TEAL_SOFT, radius=0.12)
shape_text(c, "**Looker stores no data.** It generates SQL against BigQuery at query time and caches results. "
              "Cost = BigQuery compute (bytes or slots) + Looker licence.", size=15, color=INK, margin=0.25)

# =====================================================================================
# 8 · MODELING MAP
# =====================================================================================
S = "2 · Concept map"
s = new_slide("BW modeling objects become tables, views and explores", kicker="Block 2 · Concept map", section=S, notes=(
    "[0:15, 3 min] InfoArea is only a folder, not a model. InfoProviders become BigQuery tables plus LookML views, "
    "and every view needs a primary key. A CompositeProvider join becomes an explore; a union becomes a derived "
    "table. All time characteristics collapse into one dimension_group."))
table(s, 0.6, 1.65, [3.6, 4.4, 4.1], [
    ["SAP BW", "Looker / Google Cloud", "Watch out"],
    ["InfoArea", "Project and content folders", "Organizational only, no semantics"],
    ["ADSO / InfoCube", "BigQuery table + LookML **view**", "Declare a `primary_key`"],
    ["CompositeProvider (join)", "**Explore** with `join:` blocks", "`relationship` must be right"],
    ["CompositeProvider (union)", "Derived table with `UNION ALL`", "Or a BigQuery view"],
    ["Characteristic + master data", "Dimensions; joined master-data view", "Texts become dimensions"],
    ["0CALDAY … 0FISCPER", "`dimension_group: { type: time }`", "`fiscal_month_offset`"],
    ["Key figure", "**Measure**", "Aggregation semantics explicit"],
], size=14, row_h=0.6)

# =====================================================================================
# 9 · BEX QUERY = EXPLORE + LOOK
# =====================================================================================
s = new_slide("A BEx query is two things that Looker separates", kicker="Block 2 · Concept map", section=S, notes=(
    "[0:18, 3 min] Key insight of the concept map. A BEx query bundles the governed field set and restrictions with "
    "a layout and variable values. Looker separates them: the Explore is the governed, reusable part in LookML; "
    "Looks and dashboard tiles are saved layouts, many per Explore. That is why one Explore typically replaces many "
    "BEx queries, and why you rationalise before migrating."))
outer = box(s, 0.6, 1.8, 4.3, 4.2, fill=WHITE, line=LINE, radius=0.05)
text(s, 0.85, 1.95, 3.8, 0.5, "BEx query", size=22, bold=True, color=INK, font=HEAD)
b1 = box(s, 0.85, 2.65, 3.8, 1.45, fill=VIOLET_SOFT, radius=0.08)
shape_text(b1, [("Field set and restrictions", 16, INK, True), ("characteristics, key figures, RKF/CKF, fixed filters", 13)], margin=0.2)
b2 = box(s, 0.85, 4.3, 3.8, 1.45, fill=AMBER_SOFT, radius=0.08)
shape_text(b2, [("Layout and variable values", 16, INK, True), ("rows/columns, drill state, user entries", 13)], margin=0.2)
arrow(s, 5.15, 3.15, 1.2, 0.45)
arrow(s, 5.15, 4.8, 1.2, 0.45, fill=AMBER)
e = box(s, 6.6, 2.4, 6.1, 1.65, fill=VIOLET, radius=0.08)
shape_text(e, [("Explore (LookML)", 20, WHITE, True), ("Governed, reusable, version-controlled: one per subject area", 14, WHITE)], margin=0.25)
l = box(s, 6.6, 4.25, 6.1, 1.65, fill=WHITE, line=AMBER, radius=0.08)
shape_text(l, [("Looks and dashboard tiles", 20, AMBER, True), ("Saved layouts and filter values: many per Explore", 14, TEXT)], margin=0.25)
text(s, 0.6, 6.3, 12.1, 0.5, "**One Explore usually replaces many BEx queries:** rationalise before you migrate.", size=17, color=INK)

# =====================================================================================
# 10 · QUERY CONSTRUCTS
# =====================================================================================
s = new_slide("BEx query constructs translate to LookML patterns", kicker="Block 2 · Concept map", section=S, notes=(
    "[0:21, 2 min] Do not read every row; pick RKF, CKF and authorizations, and come back to the rest in Block 4. "
    "Stress the last row early: no equivalent for the cell editor, planning or write-back. Saying it now protects "
    "the migration from false promises."))
table(s, 0.6, 1.65, [4.3, 7.8], [
    ["BEx", "LookML pattern"],
    ["Restricted key figure (RKF)", "Measure with `filters: [status: \"Complete\"]`"],
    ["Calculated key figure (CKF)", "Measure `type: number`: a ratio of sums"],
    ["Exception aggregation", "Derived table (PDT) at the reference grain, then aggregate"],
    ["Variables: user entry, exits", "Filters, `always_filter`, relative dates (“this fiscal year”)"],
    ["Formula / text variables", "`parameter` + Liquid, `label_from_parameter`"],
    ["Analysis authorizations", "User attributes + `access_filter`; `access_grant` for fields"],
    ["Hierarchies", "Flattened level columns + `drill_fields`"],
    ["Report-Report Interface (RRI)", "`link:`, drill fields, dashboard links"],
    ["Cell editor, planning, write-back", "**No Looker equivalent:** say so early"],
], size=14, row_h=0.5, highlight={9: AMBER_SOFT})

# =====================================================================================
# 11 · QUIZ
# =====================================================================================
s = new_slide("Quick quiz: where does it live in Looker?", kicker="Block 2 · Concept map", section=S, notes=(
    "[0:23, 2 min] Call-outs from the room. Answers: (1) a measure with filters: [status: \"Complete\"] in the view. "
    "(2) A user attribute plus access_filter on the explore. (3) A dimension exposed in the explore's field picker, "
    "curated with fields:. (4) A relative date filter or an always_filter default such as ‘this fiscal year’."))
qs = [("Restricted key figure", "“Revenue, Complete orders”"), ("Analysis authorization", "on region"),
      ("Free characteristic", "“Brand”"), ("Query variable", "“Current fiscal year”")]
for i, (a, b_) in enumerate(qs):
    x = 0.6 + (i % 2) * 6.2
    y = 1.75 + (i // 2) * 2.45
    c = box(s, x, y, 5.9, 2.15, fill=VIOLET_SOFT, radius=0.06)
    circle_num(s, x + 0.3, y + 0.3, i + 1, d=0.6, size=18)
    text(s, x + 1.15, y + 0.32, 4.5, 1.6, [f"**{a}**", b_], size=20, color=INK)
text(s, 0.6, 6.55, 12.1, 0.4, "Call out the LookML object or parameter. Answers in 2 minutes.", size=15, color=MUTED)

# =====================================================================================
# 12 · LOOKML ANATOMY
# =====================================================================================
S = "3 · LookML core and fanout"
s = new_slide("LookML anatomy: models, views, explores", kicker="Block 3 · LookML core", section=S, notes=(
    "[0:25, 2 min] Three file types. The model file holds the connection, includes and explores; view files hold "
    "the table, dimensions and measures; manifest.lkml holds project settings and constants. The explore on the "
    "right is the governed part of a BEx query: a fixed restriction, plus a join to the order header."))
files = [("*.model.lkml", "connection, include, explore, datagroup"),
         ("*.view.lkml", "sql_table_name, dimensions, measures, primary_key"),
         ("manifest.lkml", "project settings, constants")]
for i, (f, d) in enumerate(files):
    y = 1.75 + i * 1.5
    c = box(s, 0.6, y, 4.6, 1.25, fill=VIOLET_SOFT, radius=0.08)
    shape_text(c, [(f"`{f}`", 16, VIOLET, True), (d, 14, TEXT)], margin=0.22)
code(s, 5.5, 1.75, 7.2, 4.3, '''# models/sales.model.lkml
connection: "bq_learning"
include: "/views/*.view.lkml"

explore: order_items {
  sql_always_where:
    ${order_items.status} NOT IN ('Cancelled','Returned') ;;
  join: orders {
    type: left_outer
    relationship: many_to_one
    sql_on: ${order_items.order_id} = ${orders.id} ;;
  }
}''', size=13)
text(s, 0.6, 6.35, 12.1, 0.4, "Development Mode → Git branch → pull request → deploy: the transport path, in Git.",
     size=15, color=MUTED)

# =====================================================================================
# 13 · JOINS
# =====================================================================================
s = new_slide("Joins: type is SQL, relationship is cardinality", kicker="Block 3 · LookML core", section=S, notes=(
    "[0:27, 2 min] type is the SQL join type. relationship is the cardinality, from the explore's base view to the "
    "joined view. Confusing them was one of the most frequent errors in the roadmap we reviewed. The primary key "
    "on every view is what lets Looker protect measures when a join multiplies rows: symmetric aggregates."))
code(s, 0.6, 1.75, 6.2, 3.3, '''view: orders {
  sql_table_name: `thelook_ecommerce.orders` ;;
  dimension: id {
    primary_key: yes
    type: number
    sql: ${TABLE}.order_id ;;
  }
  measure: total_shipping {
    type: sum
    sql: ${TABLE}.shipping_cost ;;
  }
}''', size=13)
rows_ = [("type:", "left_outer · inner · full_outer · cross", "The SQL join"),
         ("relationship:", "many_to_one · one_to_many · one_to_one · many_to_many", "The cardinality"),
         ("primary_key: yes", "On every view, including derived tables", "Enables symmetric aggregates")]
for i, (k, v, d) in enumerate(rows_):
    y = 1.75 + i * 1.15
    c = box(s, 7.1, y, 5.6, 1.0, fill=VIOLET_SOFT if i < 2 else TEAL_SOFT, radius=0.08)
    shape_text(c, [(f"`{k}`  {d}", 15, VIOLET if i < 2 else TEAL, True), (v, 13, TEXT)], margin=0.2)
c = box(s, 0.6, 5.35, 12.1, 1.3, fill=AMBER_SOFT, radius=0.08)
shape_text(c, [("Rule of thumb", 15, AMBER, True),
               ("Every view has a primary key. Every join declares its relationship. "
                "Test totals with every join active.", 17, INK)], margin=0.25)

# =====================================================================================
# 14 · FANOUT EXPLAINED
# =====================================================================================
s = new_slide("Fanout: one header value, counted once per line", kicker="Block 3 · LookML core", section=S, notes=(
    "[0:29, 2 min] Draw it: order 1001 has a shipping cost of 10.00 on the header. Join it to its three lines and "
    "the 10.00 appears on every joined row. SUM returns 30.00. Nothing errors. Now you know what Analyst B did. "
    "Next: you will measure it yourself."))
text(s, 0.6, 1.6, 4, 0.4, "orders (header grain)", size=14, color=MUTED, bold=True)
table(s, 0.6, 2.05, [1.6, 2.2], [["order_id", "shipping_cost"], ["1001", "10.00"]], size=15, row_h=0.55, name="Header")
arrow(s, 4.7, 2.35, 0.9, 0.45)
text(s, 5.9, 1.6, 6, 0.4, "orders ⋈ order_items (line grain)", size=14, color=MUTED, bold=True)
table(s, 5.9, 2.05, [1.5, 1.3, 2.3, 1.6], [["order_id", "line", "shipping_cost", "net_value"],
                                          ["1001", "1", "10.00", "84.00"], ["1001", "2", "10.00", "39.50"],
                                          ["1001", "3", "10.00", "120.00"]],
      size=15, row_h=0.55, highlight={1: AMBER_SOFT, 2: AMBER_SOFT, 3: AMBER_SOFT}, name="Joined")
stat(s, 5.9, 4.55, 3.2, 1.6, "30.00", "SUM(shipping_cost) after the join", AMBER_SOFT, AMBER, vsize=36, lsize=13)
stat(s, 9.4, 4.55, 3.3, 1.6, "10.00", "the truth, at header grain", TEAL_SOFT, TEAL, vsize=36, lsize=13)
c = box(s, 0.6, 4.55, 4.9, 1.6, fill=VIOLET_SOFT, radius=0.08)
shape_text(c, [("Nothing errors.", 20, INK, True), ("The number is just wrong, and it looks exactly as credible.", 15)], margin=0.25)

# =====================================================================================
# 15 · IN-CLASS EXERCISE
# =====================================================================================
s = new_slide("In-class exercise E02: measure the fanout", kicker="Block 3 · Hands-on, in pairs", section=S, notes=(
    "[0:31, 8 min] Pairs. Database built with python build_lab.py. Walk the room. Most pairs find the inflated value "
    "in about 3 minutes; push the fast ones to Fix B, the symmetric aggregate. Fallback: run it on the projector and "
    "let pairs predict each number before you reveal it."))
steps = ["Sum `shipping_cost` from `thelook.orders` for booked orders",
         "Join `orders` to `order_items` and sum `shipping_cost` again",
         "Divide step 2 by step 1. What business quantity is that?",
         "Fix A: aggregate each table at its own grain, then combine",
         "Stretch, Fix B: `SUM(DISTINCT pk·10⁹ + cents) − SUM(DISTINCT pk·10⁹)`"]
for i, st_ in enumerate(steps):
    y = 1.7 + i * 0.86
    circle_num(s, 0.6, y, i + 1, d=0.55, size=16, fill=AMBER if i == 4 else VIOLET)
    text(s, 1.35, y + 0.05, 7.0, 0.6, st_, size=17, anchor=MSO_ANCHOR.MIDDLE)
t = box(s, 8.9, 1.7, 3.8, 2.0, fill=AMBER_SOFT, radius=0.08)
shape_text(t, [("8 min", 54, AMBER, True), ("in pairs", 16, TEXT)], align=PP_ALIGN.CENTER)
code(s, 8.9, 3.95, 3.8, 1.55, '''python build_lab.py
duckdb data/lab.duckdb''', size=13)
text(s, 8.9, 5.65, 3.8, 0.9, "Booked = status not in Cancelled, Returned. Tasks: LAB_WORKBOOK.md, Exercise 2.",
     size=13, color=MUTED)

# =====================================================================================
# 16 · DEBRIEF
# =====================================================================================
s = new_slide("Debrief: the join inflated shipping by 2.5×", kicker="Block 3 · Debrief", section=S, notes=(
    "[0:39, 3 min] Reveal. Truth 224,229.27; inflated 560,729.25; factor 2.501, the average number of lines per "
    "order. Both fixes return the truth. Looker writes Fix B for you, using a hash of the primary key, whenever a "
    "measure sits on the 'one' side of a join that fans out. But only if the primary key is declared and the "
    "relationship is right. A wrong relationship: one_to_one silently disables the protection. Check: you join "
    "customers to orders: which measures are at risk? Sums and averages defined in customers."))
cd = CategoryChartData()
cd.categories = ["Truth (header)", "After join", "Fix A: own grain", "Fix B: symmetric"]
cd.add_series("Shipping cost", (224229.27, 560729.25, 224229.27, 224229.27))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(7.4), Inches(5.0), cd)
gf.name = "Fanout chart"
ch = gf.chart
style_chart(ch, 13)
ch.has_legend = False
ch.has_title = False
plot = ch.plots[0]
plot.gap_width = 60
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = '#,##0', False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size, dl.font.bold, dl.font.color.rgb = Pt(14), True, INK
for i, pt in enumerate(plot.series[0].points):
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = AMBER if i == 1 else TEAL
va = ch.value_axis
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = RGBColor(0xE6, 0xE3, 0xF0)
va.tick_labels.number_format, va.tick_labels.number_format_is_linked = '#,##0', False
va.format.line.fill.background()
va.tick_labels.font.size = Pt(12)
ca = ch.category_axis
ca.tick_labels.font.size = Pt(13)
ca.format.line.color.rgb = LINE
stat(s, 8.4, 1.7, 4.3, 1.7, "× 2.501", "inflation factor = average lines per order", AMBER_SOFT, AMBER, vsize=38, lsize=14)
c = box(s, 8.4, 3.65, 4.3, 2.95, fill=VIOLET_SOFT, radius=0.06)
shape_text(c, [("Looker writes Fix B for you", 16, VIOLET, True),
               ("`SUM(DISTINCT hash(pk) + value)`", 12, INK), ("`− SUM(DISTINCT hash(pk))`", 12, INK),
               ("only if every view has a `primary_key` and every join a correct `relationship`.", 14, TEXT)],
           anchor=MSO_ANCHOR.TOP, margin=0.22, space_after=6)

# =====================================================================================
# 17 · RKF / CKF
# =====================================================================================
S = "4 · Translating hard BEx constructs"
s = new_slide("RKF and CKF: and why the order of operations matters", kicker="Block 4 · Hard BEx constructs", section=S, notes=(
    "[0:40, 3 min] RKF is a measure with filters. CKF is a measure of type number computed from other measures. "
    "Demo E03: averaging line margins gives 41.32 %; the ratio of sums gives 43.98 %. Finance reports the second. "
    "BW's OLAP engine computed CKFs after aggregation; in SQL the order of operations is yours to get right. "
    "Misconception: type: average on a ratio column is fine. It is not."))
code(s, 0.6, 1.7, 6.6, 4.95, '''measure: revenue {
  type: sum
  sql: ${net_value} ;;
}
measure: revenue_complete {          # RKF
  type: sum
  sql: ${net_value} ;;
  filters: [status: "Complete"]
}
measure: gross_margin_pct {          # CKF
  type: number
  sql: (${revenue} - ${cogs})
       / NULLIF(${revenue}, 0) ;;
  value_format_name: percent_1
}''', size=13)
stat(s, 7.55, 1.7, 5.15, 2.25, "41.32 %", "AVG of line margins: wrong", AMBER_SOFT, AMBER, vsize=48, lsize=15)
stat(s, 7.55, 4.15, 5.15, 2.25, "43.98 %", "ratio of sums: what finance reports", TEAL_SOFT, TEAL, vsize=48, lsize=15)
text(s, 7.55, 6.45, 5.15, 0.4, "Gross margin, booked orders 2025 (Exercise 3)", size=12, color=MUTED)

# =====================================================================================
# 18 · EXCEPTION AGGREGATION
# =====================================================================================
s = new_slide("Exception aggregation: three “averages”, one right answer", kicker="Block 4 · Hard BEx constructs", section=S, notes=(
    "[0:43, 3 min] Same 2025 data, three averages. 534.86 is the BW exception aggregation: average monthly revenue "
    "per active customer, over the reference characteristics customer x month. 159.99 divides by all calendar months, "
    "including months a customer did not buy. 179.26 is the average order line. Pattern in LookML: a derived table at "
    "the reference grain, persisted as a PDT, then aggregate on top. Exercise 5."))
stat(s, 0.6, 1.75, 4.0, 3.0, "534.86", "average monthly revenue per active customer (customer × month)", TEAL_SOFT, TEAL, vsize=50, lsize=15)
stat(s, 4.65 + 0.02, 1.75, 4.0, 3.0, "159.99", "revenue ÷ customers ÷ 12 calendar months", VIOLET_SOFT, MUTED, vsize=50, lsize=15)
stat(s, 8.7, 1.75, 4.0, 3.0, "179.26", "average order line value", VIOLET_SOFT, MUTED, vsize=50, lsize=15)
c = box(s, 0.6, 5.05, 12.1, 1.55, fill=WHITE, line=LINE, radius=0.06)
shape_text(c, [("Pattern", 15, VIOLET, True),
               ("Derived table at the reference grain (customer × month), persisted as a PDT, then aggregated on top.", 17, INK)],
           margin=0.25)

# =====================================================================================
# 19 · HIERARCHIES
# =====================================================================================
s = new_slide("Hierarchies: flatten them into level columns", kicker="Block 4 · Hard BEx constructs", section=S, notes=(
    "[0:46, 3 min] Looker has no hierarchy-node object. Flatten the parent-child hierarchy with a recursive CTE into "
    "level columns, and fill down short branches: the UK sits at level 3 while Germany sits at level 4. Then drill "
    "with drill_fields. Write lost features into the risk register: time-dependent hierarchies, posted nodes, "
    "expand-to-level. Exercise 6."))
nodes = {"Global Sales": (1.9, 1.75), "EMEA": (1.9, 2.75), "DACH": (0.6, 3.75), "Western Europe": (2.25, 3.75),
         "United Kingdom": (3.9, 3.75), "Germany": (0.6, 4.75), "France": (1.75, 4.75), "Spain": (2.9, 4.75)}
edges = [("Global Sales", "EMEA"), ("EMEA", "DACH"), ("EMEA", "Western Europe"), ("EMEA", "United Kingdom"),
         ("DACH", "Germany"), ("Western Europe", "France"), ("Western Europe", "Spain")]
NW, NH = 1.5, 0.5
widths_ = {"Germany": 1.05, "France": 1.05, "Spain": 1.05}
for a, b_ in edges:
    (xa, ya), (xb, yb) = nodes[a], nodes[b_]
    line(s, xa + widths_.get(a, NW) / 2, ya + NH, xb + widths_.get(b_, NW) / 2, yb, color=RGBColor(0xB9, 0xAE, 0xF5), width=1.75)
for n_, (x, y) in nodes.items():
    w = widths_.get(n_, NW)
    leaf = n_ in ("Germany", "France", "Spain", "United Kingdom")
    b = box(s, x, y, w, NH, fill=TEAL_SOFT if leaf else VIOLET_SOFT, line=TEAL if n_ == "United Kingdom" else None, radius=0.2)
    shape_text(b, n_, size=12, color=INK, bold=True, align=PP_ALIGN.CENTER, margin=0.03)
text(s, 0.6, 5.45, 5.0, 0.6, "United Kingdom is a leaf at level 3; Germany at level 4.", size=13, color=MUTED)
arrow(s, 5.65, 3.35, 0.6, 0.4)
table(s, 6.45, 1.75, [1.2, 1.15, 1.85, 2.05], [
    ["level_1", "level_2", "level_3", "level_4"],
    ["Global", "EMEA", "DACH", "Germany"],
    ["Global", "EMEA", "Western Europe", "France"],
    ["Global", "EMEA", "United Kingdom", "**United Kingdom**"],
], size=13, row_h=0.55, highlight={3: TEAL_SOFT}, name="Flattened")
text(s, 6.45, 4.1, 6.25, 0.4, "fill-down for short branches (recursive CTE)", size=13, color=MUTED)
c = box(s, 6.45, 4.7, 6.25, 1.6, fill=AMBER_SOFT, radius=0.06)
shape_text(c, [("Migration risk register", 15, AMBER, True),
               ("No hierarchy-node object: time-dependent hierarchies, posted nodes and expand-to-level need a design.", 14, INK)],
           margin=0.22)

# =====================================================================================
# 20 · STOCK
# =====================================================================================
s = new_slide("Stock key figures: never sum across days", kicker="Block 4 · Hard BEx constructs", section=S, notes=(
    "[0:49, 3 min] BW non-cumulative key figures. Summing daily balances over December 2025 gives 2,264,947 units, "
    "which is meaningless. The closing stock is 73,650; the average daily stock is 73,063. Model stock as a daily "
    "snapshot with an is_period_end flag. Sum across products, never across days. Exercise 7."))
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
cd = CategoryChartData()
cd.categories = months
cd.add_series("Closing stock (period end)", (83734, 83498, 82957, 82014, 80631, 79581, 78264, 76903, 75588, 73960, 75660, 73650))
cd.add_series("Average daily stock", (82775, 82491, 82462, 81975, 81047, 80125, 79282, 78296, 77402, 76146, 74793, 73063))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.6), Inches(7.6), Inches(5.0), cd)
gf.name = "Stock chart"
ch = gf.chart
style_chart(ch, 12)
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(13)
for ser, col in zip(ch.plots[0].series, (TEAL, VIOLET)):
    ser.format.line.color.rgb = col
    ser.format.line.width = Pt(2.5)
    ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col
    ser.marker.format.line.color.rgb = col
    ser.smooth = False
va = ch.value_axis
va.minimum_scale, va.maximum_scale = 70000, 86000
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = RGBColor(0xE6, 0xE3, 0xF0)
va.tick_labels.number_format, va.tick_labels.number_format_is_linked = '#,##0', False
va.tick_labels.font.size = Pt(12)
va.format.line.fill.background()
ch.category_axis.tick_labels.font.size = Pt(12)
ch.category_axis.format.line.color.rgb = LINE
stat(s, 8.55, 1.7, 4.15, 2.3, "2,264,947", "Dec 2025, daily balances summed: meaningless", AMBER_SOFT, AMBER, vsize=40, lsize=14)
stat(s, 8.55, 4.25, 4.15, 2.3, "73,650", "Dec 2025 closing stock (units, period end)", TEAL_SOFT, TEAL, vsize=40, lsize=14)

# =====================================================================================
# 21 · CURRENCY & VARIABLES
# =====================================================================================
s = new_slide("Currency and variables: parameters, in two syntaxes", kicker="Block 4 · Hard BEx constructs", section=S, notes=(
    "[0:52, 3 min] Currency translation: join an FX-rate table on date and currency, and let a parameter choose the "
    "target currency. That is the BEx translation type plus a variable. Liquid in Looker, Jinja in the lab's "
    "Superset: same idea. With ccy = EUR, January 2025 revenue is 372,957.16. Exercise 8. Misconception: LAG(x, 12) "
    "for last year. Only if no month is missing, and 236 of 240 products have gaps. Join on the date."))
text(s, 0.6, 1.6, 6, 0.4, "Looker: parameter + Liquid", size=15, color=VIOLET, bold=True)
code(s, 0.6, 2.05, 6.3, 3.9, '''parameter: target_currency {
  type: unquoted
  allowed_value: { value: "EUR" }
  allowed_value: { value: "USD" }
  default_value: "EUR"
}
# in the explore
join: fx_rates {
  relationship: many_to_one
  sql_on: ${fx_rates.rate_date}
        = ${order_items.created_date}
    AND ${fx_rates.currency} =
      '{% parameter order_items.target_currency %}' ;;
}''', size=12)
text(s, 7.2, 1.6, 5.5, 0.4, "Lab: Superset SQL Lab + Jinja", size=15, color=TEAL, bold=True)
code(s, 7.2, 2.05, 5.5, 2.35, '''JOIN bw_lab.fx_rates fx
  ON fx.rate_date = e.created_date
 AND fx.currency = '{{ ccy }}'
-- Parameters: {"ccy": "EUR"}''', size=12)
stat(s, 7.2, 4.6, 5.5, 1.35, "372,957.16", "Jan 2025 revenue in EUR (ccy = EUR)", TEAL_SOFT, TEAL, vsize=30, lsize=13)
text(s, 0.6, 6.25, 12.1, 0.45, "Prior year: join on the date, not `LAG(x, 12)`. 236 of 240 products have months with no sales.",
     size=15, color=INK)

# =====================================================================================
# 22 · SECURITY
# =====================================================================================
S = "5 · Operating the layer"
s = new_slide("Security is declared in the model, in five layers", kicker="Block 5 · Operating the layer", section=S, notes=(
    "[0:55, 3 min] IAM controls who signs in to Looker (Google Cloud core): roles/looker.admin, instanceUser, viewer. "
    "Roles = permission set + model set, assigned to groups. User attributes + access_filter restrict rows: that is "
    "the analysis-authorization equivalent. access_grant hides fields such as cost. Folders protect content. In the lab, "
    "Superset Row Level Security emulates access_filter, including one rule driven by an attribute table through "
    "current_username(). Exercise 9."))
layers = [("IAM", "who can sign in and administer the instance", 12.1),
          ("Roles = permission set + model set", "what a user can do, assigned to groups", 11.2),
          ("User attributes + access_filter", "which rows: the analysis-authorization equivalent", 10.3),
          ("access_grant", "which fields and explores, e.g. cost", 9.4),
          ("Folder permissions", "which content", 8.5)]
for i, (k, d, w) in enumerate(layers):
    y = 1.7 + i * 0.86
    x = 0.6 + (12.1 - w) / 2
    fills = [INK, RGBColor(0x3E, 0x2E, 0x8F), VIOLET, RGBColor(0x7E, 0x66, 0xE0), RGBColor(0xA8, 0x97, 0xEE)]
    b = box(s, x, y, w, 0.74, fill=fills[i], radius=0.18)
    shape_text(b, f"**{k}**  ·  {d}", size=15, color=WHITE, align=PP_ALIGN.CENTER)
c = box(s, 0.6, 6.15, 12.1, 0.7, fill=TEAL_SOFT, radius=0.15)
shape_text(c, "Lab: Superset Row Level Security → `region = 'EMEA'`, or one rule for all users driven by `current_username()`",
           size=14, color=INK, margin=0.25)

# =====================================================================================
# 23 · PERFORMANCE
# =====================================================================================
s = new_slide("Performance: design it in, and know what rolls up", kicker="Block 5 · Operating the layer", section=S, notes=(
    "[0:58, 3 min] Partition pruning: the year filter reads 1 of 3 partitions; in BigQuery the bill follows bytes "
    "scanned. An aggregate table returns exactly the same 2025 revenue from far fewer rows. But distinct counts do not "
    "roll up: summing monthly x category distinct orders gives 27,957 against 12,567 true distinct orders. Looker's "
    "aggregate awareness knows this rule; hand-built rollups often do not. Exercise 10."))
perf = [("1 of 3", "files read with a partition filter", "BigQuery bills bytes scanned, so prune on the partition column", TEAL_SOFT, TEAL),
        ("= 5,665,732.16", "aggregate table and base table agree", "Aggregate awareness must be invisible to users", VIOLET_SOFT, VIOLET),
        ("27,957 ≠ 12,567", "summed distinct orders vs true distinct orders", "Distinct counts do not roll up", AMBER_SOFT, AMBER)]
for i, (v, l_, d, f, c_) in enumerate(perf):
    x = 0.6 + i * 4.1
    b = box(s, x, 1.75, 3.85, 3.4, fill=f, radius=0.05)
    shape_text(b, [(v, 32, c_, True), (l_, 15, INK, True), ("", 6), (d, 14, TEXT)], anchor=MSO_ANCHOR.TOP, margin=0.28)
text(s, 0.6, 5.5, 12.1, 0.6, "Looker levers: datagroups · incremental PDTs · `aggregate_table` · BigQuery partitioning, clustering, BI Engine",
     size=15, color=MUTED)

# =====================================================================================
# 24 · RECONCILIATION
# =====================================================================================
s = new_slide("Reconciliation as tests: fix the model, not the query", kicker="Block 5 · Live demo", section=S, notes=(
    "[1:01, 4 min] LIVE: python run_tests.py tests/E11_reconciliation_naive.sql. 1 passed, 4 failed. Ask for "
    "hypotheses. Root cause: BW posted on the CET date, the lake stores UTC timestamps. Orders created between 23:00 "
    "and 24:00 UTC belong to the next day in BW. Fix in the model with a posting_date_cet dimension; rerun: 5 passed. "
    "Note that EMEA passed even in the naive run: one passing cut proves little, so pick cuts that cross period "
    "boundaries. Exercise 11; in Looker these are test: blocks."))
P, F = TEAL_SOFT, AMBER_SOFT
table(s, 0.6, 1.7, [3.3, 1.4, 1.55], [
    ["Naive test (UTC dates)", "Diff", "Result"],
    ["FY2024 revenue", "+1,036.34", "FAIL"],
    ["Jan 2025 · AMER", "−7.37", "FAIL"],
    ["Jan 2025 · APAC", "−118.20", "FAIL"],
    ["Jan 2025 · EMEA", "0.00", "pass"],
    ["Distinct orders 2025", "−2", "FAIL"],
], size=14, row_h=0.55, highlight={1: F, 2: F, 3: F, 4: P, 5: F}, name="Naive tests")
arrow(s, 7.05, 3.05, 0.8, 0.45)
c = box(s, 8.05, 1.7, 4.65, 2.25, fill=VIOLET_SOFT, radius=0.06)
shape_text(c, [("Root cause", 15, VIOLET, True),
               ("BW posted on the CET date; the lake stores UTC. 23:00–24:00 UTC is the next day in BW.", 15, INK)],
           anchor=MSO_ANCHOR.TOP, margin=0.22)
stat(s, 8.05, 4.15, 4.65, 1.75, "5 passed, 0 failed", "after adding `posting_date_cet` to the model", TEAL_SOFT, TEAL, vsize=28, lsize=14)
code(s, 0.6, 5.35, 6.25, 0.55, "python run_tests.py tests/E11_reconciliation_naive.sql", size=12)
text(s, 0.6, 6.15, 12.1, 0.5, "One passing cut proves little: choose cuts that cross period boundaries.", size=15, color=INK)

# =====================================================================================
# 25 · MIGRATION METHOD
# =====================================================================================
S = "6 · Migration and AI"
s = new_slide("Migrate by rationalising, not by porting", kicker="Block 6 · Migration and AI", section=S, notes=(
    "[1:05, 3 min] Seven steps. Inventory with BW usage statistics; retire the unused queries, often 40 to 60 percent; "
    "cluster the rest into a few Explores; map with the concept table; reconcile with tests; run in parallel; cut over "
    "by user group. SAP data path: BDC Connect (zero-copy), Cortex Framework v7, BigQuery Connector for SAP, "
    "Datasphere replication."))
steps7 = ["Inventory", "Retire", "Cluster", "Map", "Reconcile", "Parallel run", "Cut over"]
sub7 = ["BW usage stats", "often 40–60 %", "into few Explores", "concept table", "as tests", "both systems", "by user group"]
cw7 = 12.1 / 7
for i, (st_, sb) in enumerate(zip(steps7, sub7)):
    x = 0.6 + i * cw7
    ch_ = box(s, x, 1.9, cw7 + 0.05, 1.15, fill=VIOLET if i % 2 == 0 else RGBColor(0x7E, 0x66, 0xE0), shape=MSO_SHAPE.CHEVRON)
    shape_text(ch_, f"{i + 1}", size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER, margin=0.02)
    text(s, x + 0.05, 3.2, cw7 - 0.1, 0.4, st_, size=15, bold=True, color=INK, align=PP_ALIGN.CENTER)
    text(s, x + 0.05, 3.6, cw7 - 0.1, 0.4, sb, size=12, color=MUTED, align=PP_ALIGN.CENTER)
text(s, 0.6, 4.5, 12.1, 0.4, "SAP data path into BigQuery", size=15, color=VIOLET, bold=True)
paths = [("BDC Connect for BigQuery", "zero-copy sharing with SAP Business Data Cloud"),
         ("Cortex Framework v7", "SAP data models; Dataform; incremental by default"),
         ("BigQuery Connector for SAP", "SLT-based replication"),
         ("Datasphere replication", "replication flows into BigQuery")]
for i, (k, d) in enumerate(paths):
    x = 0.6 + i * 3.08
    b = box(s, x, 4.95, 2.88, 1.6, fill=VIOLET_SOFT, radius=0.06)
    shape_text(b, [(k, 14, INK, True), (d, 12, TEXT)], anchor=MSO_ANCHOR.TOP, margin=0.18)

# =====================================================================================
# 26 · AI + OUT OF SCOPE
# =====================================================================================
s = new_slide("AI is only as good as the model under it", kicker="Block 6 · Migration and AI", section=S, notes=(
    "[1:08, 2 min] Gemini in Looker and Conversational Analytics generate queries against governed Explores; "
    "Conversational Analytics is generally available, with an API for agents. Field labels and descriptions act as "
    "prompts: curate them. Out of scope for Looker: planning (BW-IP/BPC), write-back, the BEx cell editor."))
flow = ["Business question", "Gemini", "Governed Explore", "SQL", "BigQuery"]
for i, f_ in enumerate(flow):
    x = 0.6 + i * 1.62
    b = box(s, x, 1.95, 1.42, 1.1, fill=VIOLET if f_ == "Governed Explore" else VIOLET_SOFT, radius=0.12)
    shape_text(b, f_, size=13, color=WHITE if f_ == "Governed Explore" else INK, bold=True, align=PP_ALIGN.CENTER, margin=0.05)
    if i < 4:
        arrow(s, x + 1.44, 2.35, 0.16, 0.3)
c = box(s, 0.6, 3.4, 7.9, 3.1, fill=WHITE, line=LINE, radius=0.05)
shape_text(c, [("Make the model AI-ready", 16, VIOLET, True),
               ("Labels and descriptions are prompts: write them for a business reader", 14, TEXT),
               ("Curate fields with `fields:`; hide technical keys", 14, TEXT),
               ("Unambiguous measure names: `total_revenue`, not `rev2`", 14, TEXT),
               ("Measure answer quality before and after (roadmap Phase 6)", 14, TEXT)], anchor=MSO_ANCHOR.TOP, margin=0.25,
           space_after=8)
o = box(s, 8.85, 1.95, 3.85, 4.55, fill=AMBER_SOFT, radius=0.05)
shape_text(o, [("Not a Looker capability", 17, AMBER, True), ("", 6), ("Planning (BW-IP / BPC)", 16, INK),
               ("Write-back", 16, INK), ("BEx cell editor", 16, INK), ("", 6),
               ("Keep these in SAP or a planning tool, and say so early.", 14, TEXT)], anchor=MSO_ANCHOR.TOP, margin=0.28,
           space_after=8)

# =====================================================================================
# 27 · TAKEAWAYS
# =====================================================================================
S = "Wrap-up"
s = new_slide("Five things to take home", kicker="Wrap-up", section=S, dark=True, notes=(
    "[1:10, 2 min] Read them slowly. Then hand out the exit ticket."))
tk = ["The semantic layer is the product: define once, in code, under version control.",
      "Primary keys and relationships keep totals correct: they are not optional.",
      "Design aggregation semantics explicitly: ratio of sums, exception aggregation, stock.",
      "Security, performance and reconciliation tests belong in the model, not in each report.",
      "Migrate by rationalising, not by porting, and say what Looker does not do."]
for i, t_ in enumerate(tk):
    y = 1.75 + i * 0.98
    circle_num(s, 0.6, y, i + 1, d=0.6, fill=RGBColor(0xB9, 0xAE, 0xF5), color=INK, size=18)
    text(s, 1.45, y + 0.04, 11.2, 0.6, t_, size=20, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================================
# 28 · LAB MAP
# =====================================================================================
s = new_slide("The lab: Google Cloud concepts on your laptop", kicker="Wrap-up · Homework", section=S, notes=(
    "[1:12, 1 min] What the lab emulates and what it does not. Not emulated: automatic symmetric aggregates, aggregate "
    "awareness routing, IAM, Gemini, Looker's Git workflow. Those are covered conceptually. Setup in lab/README.md; "
    "Superset verified on 6.1.0 and 5.0.0."))
table(s, 0.6, 1.65, [3.9, 4.6, 3.6], [
    ["Google Cloud / Looker", "Lab", "Fidelity"],
    ["BigQuery `thelook_ecommerce`", "DuckDB schema `thelook` (MD5-seeded)", "High for SQL"],
    ["LookML explore + measures", "SQL view + Superset dataset metrics", "Good"],
    ["Liquid parameters", "Superset Jinja (`{{ ccy }}`)", "Good"],
    ["access_filter, user attributes", "Superset Row Level Security", "Good (verified)"],
    ["PDT, aggregate_table", "`CREATE TABLE AS`, manual rollup", "No auto-routing"],
    ["LookML `test:`", "`run_tests.py` + SQL assertions", "Good"],
    ["Dashboards / Looker Studio", "Superset dashboards, native filters", "Good"],
    ["Gemini, IAM, Git dev mode", "Not emulated", "Concept only"],
], size=14, row_h=0.56, highlight={8: AMBER_SOFT})

# =====================================================================================
# 29 · EXIT TICKET + HOMEWORK
# =====================================================================================
s = new_slide("Exit ticket and homework", kicker="Wrap-up", section=S, dark=True, notes=(
    "[1:13, 2 min] Three questions on paper or in the chat; answer key in the lecture notes, section 5. Homework: "
    "the 12 lab exercises, about 6 to 8 hours. Submit SQL, the 5-passed test output with a root-cause note, a dashboard "
    "export, and one page: three things that would break if we ported our BEx queries one-to-one. Thank you."))
qs = ["Write the LookML measure types for an RKF “Revenue, Complete” and a CKF “Margin %”.",
      "Looker shows 2.5× the BEx total after adding a join. Name the problem and the two declarations to check.",
      "Looker and BEx disagree only on cuts at period boundaries. Give a likely cause and where to fix it."]
text(s, 0.6, 1.7, 6.3, 0.4, "EXIT TICKET", size=13, color=RGBColor(0xB9, 0xAE, 0xF5), bold=True, font=HEAD)
for i, q in enumerate(qs):
    y = 2.2 + i * 1.35
    circle_num(s, 0.6, y, i + 1, d=0.5, fill=RGBColor(0xB9, 0xAE, 0xF5), color=INK, size=15)
    text(s, 1.3, y, 5.6, 1.2, q, size=16, color=WHITE)
hw = box(s, 7.4, 1.7, 5.3, 4.9, fill=RGBColor(0x34, 0x2D, 0x63), radius=0.05)
shape_text(hw, [("HOMEWORK", 13, RGBColor(0xB9, 0xAE, 0xF5), True), ("12 lab exercises, about 6–8 h", 20, WHITE, True),
                ("", 6), ("lab/README.md: setup (DuckDB, Superset)", 14, WHITE),
                ("lab/LAB_WORKBOOK.md: tasks and checkpoints", 14, WHITE),
                ("Submit: SQL files, test output “5 passed”, dashboard export", 14, WHITE),
                ("One page: three things that break if we port BEx one-to-one", 14, WHITE)],
           anchor=MSO_ANCHOR.TOP, margin=0.3, space_after=9)

# ---------------- sections (PowerPoint 2010+ section list) ----------------
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
pres_el = prs.part._element
sld_ids = [sid.get("id") for sid in pres_el.find(qn("p:sldIdLst")).findall(qn("p:sldId"))]
order = []
for (sl, sec), sid in zip(SLIDES, sld_ids):
    if not order or order[-1][0] != sec:
        order.append((sec, []))
    order[-1][1].append(sid)
extLst = pres_el.find(qn("p:extLst"))
if extLst is None:
    extLst = etree.SubElement(pres_el, qn("p:extLst"))
ext = etree.SubElement(extLst, qn("p:ext")); ext.set("uri", "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}")
secLst = etree.SubElement(ext, f"{{{P14}}}sectionLst", nsmap={"p14": P14})
for name, ids in order:
    se = etree.SubElement(secLst, f"{{{P14}}}section"); se.set("name", name)
    se.set("id", "{" + str(uuid.uuid4()).upper() + "}")
    lst = etree.SubElement(se, f"{{{P14}}}sldIdLst")
    for i_ in ids:
        e_ = etree.SubElement(lst, f"{{{P14}}}sldId"); e_.set("id", i_)

prs.core_properties.title = "From BEx to LookML: building a trusted semantic layer on Google Cloud"
prs.core_properties.subject = "75-minute lecture"
prs.save(OUT)
print("saved", OUT, len(SLIDES), "slides")
