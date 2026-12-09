"""Build the Word lecture notes: From BEx to LookML (75-minute lecture)."""
import re
import sys

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

OUT = sys.argv[1]

INK = RGBColor(0x1F, 0x1B, 0x3A)
VIOLET = RGBColor(0x5B, 0x3F, 0xD1)
MUTED = RGBColor(0x5B, 0x5B, 0x6E)
AMBER_HEX, TEAL_HEX, TINT_HEX, VIOLET_HEX, INK_HEX = "B86E00", "1F8A78", "F1EEFC", "5B3FD1", "1F1B3A"
CODE_BG = "F5F4FA"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.2))
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.0)
CONTENT_W = 21.0 - 4.4  # cm

# ---------- styles ----------
st = doc.styles
normal = st["Normal"]
normal.font.name, normal.font.size = "Calibri", Pt(11)
normal.font.color.rgb = RGBColor(0x26, 0x26, 0x33)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

for name, size, color, before, after in (("Title", 28, INK, 0, 6), ("Heading 1", 18, INK, 18, 8),
                                         ("Heading 2", 13.5, VIOLET, 14, 6), ("Heading 3", 11.5, INK, 10, 4)):
    s = st[name]
    s.font.name, s.font.size, s.font.bold, s.font.color.rgb = "Arial", Pt(size), True, color
    s.font.italic = False
    rpr = s.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    pf = s.paragraph_format
    pf.space_before, pf.space_after, pf.keep_with_next = Pt(before), Pt(after), True
# Title style in the default template has a bottom border; remove it
tppr = st["Title"].element.get_or_add_pPr()
for b in tppr.findall(qn("w:pBdr")):
    tppr.remove(b)

for lst in ("List Bullet", "List Number", "List Bullet 2"):
    st[lst].font.name, st[lst].font.size = "Calibri", Pt(11)
    st[lst].paragraph_format.space_after = Pt(3)


# ---------- helpers ----------
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def rich(p, text, size=None, color=None, bold=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Courier New"
            r.font.size = Pt((size or 11) - 1.5)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        if size and not part.startswith("`"):
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
        if bold:
            r.bold = True
    return p


def para(text, size=None, color=None, align=None, after=None, bold=False):
    p = doc.add_paragraph()
    rich(p, text, size, color, bold)
    if text.rstrip().endswith(":") or text.startswith("**Talking points"):
        p.paragraph_format.keep_with_next = True
    if align:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullet(text, level=1):
    p = doc.add_paragraph(style="List Bullet" if level == 1 else "List Bullet 2")
    return rich(p, text)


def numbered(text):
    return rich(doc.add_paragraph(style="List Number"), text)


def h(text, level):
    return doc.add_heading(text, level=level)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def cell_margins(table, top=60, bottom=60, left=100, right=100):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); mar.append(e)
    tblPr.append(mar)


def borders(table, color="D9D5EA", size=4):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(size)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def set_widths(table, widths_cm):
    table.autofit = False
    for row in table.rows:  # never split a row across pages
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
    tbl = table._tbl
    grid = tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in table.rows:
        for c, w in zip(row.cells, widths_cm):
            c.width = Cm(w)
    tblW = tbl.tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW"); tbl.tblPr.append(tblW)
    tblW.set(qn("w:w"), str(int(sum(widths_cm) * 567))); tblW.set(qn("w:type"), "dxa")


def table(headers, rows, widths, size=9.5, header_fill=INK_HEX, zebra=True, first_col_bold=False):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t); cell_margins(t)
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c, header_fill)
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(255, 255, 255)
    # repeat header row
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for ri, row in enumerate(rows, 1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            if zebra and ri % 2 == 0:
                shade(c, "F7F6FC")
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            lines = val.split("\n") if isinstance(val, str) else [str(val)]
            for li, line in enumerate(lines):
                p = c.paragraphs[0] if li == 0 else c.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                rich(p, line, size=size, bold=(first_col_bold and ci == 0))
    set_widths(t, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def callout(label, lines, fill=TINT_HEX, label_color=VIOLET, size=10.5):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t, color=fill, size=2); cell_margins(t, 100, 100, 160, 160)
    c = t.rows[0].cells[0]
    shade(c, fill)
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
    r = p.add_run(label); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = label_color
    for line in lines:
        p = c.add_paragraph(); p.paragraph_format.space_after = Pt(2)
        if line.startswith("- "):
            rich(p, "– " + line[2:], size=size)
            p.paragraph_format.left_indent = Cm(0.3)
        else:
            rich(p, line, size=size)
    set_widths(t, [CONTENT_W])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def code(text, size=8.5):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t, color="E4E1F0", size=4); cell_margins(t, 80, 80, 140, 140)
    c = t.rows[0].cells[0]; shade(c, CODE_BG)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        r = p.add_run(line); r.font.name = "Courier New"; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0x2A, 0x22, 0x55)
        if i < len(lines) - 1:
            r.add_break()
    set_widths(t, [CONTENT_W])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def block_meta(time, slides, method):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    for label, val in (("Time  ", time), ("    Slides  ", slides), ("    Method  ", method)):
        r = p.add_run(label); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = VIOLET
        r = p.add_run(val); r.font.size = Pt(9.5); r.font.color.rgb = MUTED


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def field_run(p, instr, size=8.5):
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), instr)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    col = OxmlElement("w:color"); col.set(qn("w:val"), "5B5B6E"); rpr.append(col)
    r.append(rpr); t = OxmlElement("w:t"); t.text = "1"; r.append(t); fld.append(r)
    p._p.append(fld)


# ---------- header / footer ----------
sec.different_first_page_header_footer = True
hp = sec.header.paragraphs[0]
hr = hp.add_run("From BEx to LookML · Lecture notes"); hr.font.size = Pt(8.5); hr.font.color.rgb = MUTED
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = fp.add_run("Page "); r.font.size = Pt(8.5); r.font.color.rgb = MUTED
field_run(fp, "PAGE")
r = fp.add_run(" of "); r.font.size = Pt(8.5); r.font.color.rgb = MUTED
field_run(fp, "NUMPAGES")

# =====================================================================================
# COVER
# =====================================================================================
for _ in range(5):
    doc.add_paragraph()
para("BUSINESS INTELLIGENCE ON GOOGLE CLOUD", size=10, color=VIOLET, bold=True, after=4)
doc.add_paragraph("From BEx to LookML", style="Title")
para("Building a trusted semantic layer on Google Cloud", size=16, color=MUTED, after=24)
para("Lecture notes for a 75-minute session, with an in-class exercise and a 12-exercise lab "
     "emulated in DuckDB and Apache Superset", size=11.5, after=30)
table(["Item", "Detail"], [
    ["Duration", "75 minutes: 65 min teaching and demos, 8 min in-class exercise, plus wrap-up"],
    ["Audience", "SAP BW / BEx practitioners and graduate BI students moving to Looker on Google Cloud"],
    ["Prerequisites", "Basic SQL (joins, GROUP BY); familiarity with BEx queries helps but is not required"],
    ["Materials", "Slide deck (29 slides) · these notes · lab kit (`lab/`: DuckDB build script, 12 exercises, "
                  "solutions, tests, Superset container)"],
    ["Source", "Looker Learning Roadmap for SAP BW / BEx professionals, v2 (December 2026)"],
], [3.6, CONTENT_W - 3.6], size=10, first_col_bold=True)
page_break()

# =====================================================================================
# 1. OVERVIEW
# =====================================================================================
h("1. Session overview", 1)
h("1.1 Purpose", 2)
para("Most BI migrations fail on trust, not on technology. Business users stop using a new platform the first time it "
     "shows a number that disagrees with the old one. This session teaches the semantic-layer discipline that prevents "
     "that. It uses the SAP BW vocabulary the audience already knows as the bridge, and it is honest about where "
     "Looker works differently or has no equivalent.")
para("The lecture is deliberately hands-on. Every key idea is backed by a number that participants can reproduce on "
     "their own laptop in the lab database. That database is a deterministic synthetic copy of the e-commerce star "
     "schema used throughout the roadmap.")

h("1.2 Learning objectives", 2)
para("By the end of the session, participants can:")
for o in [
    "**Explain** why a semantic layer exists, and place Looker, Looker Studio and Looker Reports in a Google Cloud architecture.",
    "**Map** the main SAP BW / BEx objects to their Looker equivalents, and name the constructs that have no direct equivalent.",
    "**Diagnose and fix** a fanout error, and explain why primary keys and join relationships enable Looker's symmetric aggregates.",
    "**Choose** the right modeling pattern for restricted and calculated key figures, exception aggregation, hierarchies, stock key figures and currency translation.",
    "**Describe** how security, performance design and reconciliation tests make a semantic layer production-ready.",
]:
    numbered(o)

h("1.3 Session plan", 2)
table(["Time", "Block", "Content", "Method", "Slides"], [
    ["0:00–0:05", "Opening", "Hook: same question, two answers. Objectives and agenda.", "Talk, poll", "1–4"],
    ["0:05–0:15", "1 · Why a semantic layer", "Semantic layer idea; Looker product family; target architecture on Google Cloud.", "Talk", "5–7"],
    ["0:15–0:25", "2 · Concept map", "BW modeling and query objects mapped to Looker; BEx Query = Explore + Look; quick quiz.", "Talk, quiz", "8–11"],
    ["0:25–0:40", "3 · LookML core and fanout", "Model, view and explore files; joins; primary keys; **in-class exercise E02** (8 min) and debrief.", "Demo, hands-on", "12–16"],
    ["0:40–0:55", "4 · Translating hard BEx constructs", "RKF/CKF and ratio of sums; exception aggregation; hierarchies; stock; currency and variables.", "Talk, mini-demos", "17–21"],
    ["0:55–1:05", "5 · Operating the layer", "Security layers; partitioning and aggregate tables; reconciliation as tests (live demo).", "Talk, demo", "22–24"],
    ["1:05–1:10", "6 · Migration and AI", "Seven-step migration method; SAP data path; AI on the semantic layer; out of scope.", "Talk", "25–26"],
    ["1:10–1:15", "Wrap-up", "Takeaways; exit ticket; lab homework and emulation map.", "Discussion", "27–29"],
], [1.9, 3.4, 7.0, 2.3, 2.0], size=9)

h("1.4 Materials and room setup", 2)
bullet("Projector with two windows ready: the slide deck in presenter view, and a terminal in the `lab/` folder with the DuckDB shell open on `data/lab.duckdb`.")
bullet("A browser tab on the lab Superset (dataset `sem.order_items_explore` with the Exercise 3 metrics already defined).")
bullet("Participants: a laptop with Python and `pip install duckdb`, or the DuckDB CLI, plus the lab kit. Superset is optional in class and needed for the homework.")
bullet("Fallback: if fewer than half the room can run DuckDB, run Exercise 2 on the projector and let pairs predict each number before you reveal it.")

# =====================================================================================
# 2. PREPARATION
# =====================================================================================
h("2. Instructor preparation", 1)
table(["When", "Task", "Check"], [
    ["1 week before", "Send participants the lab kit and the setup line `pip install duckdb`, then `python build_lab.py`.", "They report the row count 62,579 order items."],
    ["1 day before", "Build the lab database and run `python run_solutions.py`. Compare with `instructor/solutions_output.txt`.", "All 12 solution files run."],
    ["1 day before", "Run `python run_tests.py tests/E11_reconciliation_naive.sql`.", "Exactly **1 passed, 4 failed**."],
    ["1 day before", "Start Superset (`docker compose -f superset/docker-compose.yml up -d --build`, then `init.sh`). Create the dataset and metrics of Exercise 3.", "Table chart by region shows EMEA 2,289,575.18."],
    ["Session day", "Open E02 in the DuckDB shell; keep `solutions/E02_fanout.sql` hidden.", "Shell answers `SELECT 1`."],
], [2.6, 9.0, 5.0], size=9.5)

# =====================================================================================
# 3. TEACHING NOTES
# =====================================================================================
page_break()
h("3. Teaching notes by block", 1)

# ---- Opening
h("Opening: same question, two answers", 2)
block_meta("0:00–0:05", "1–4", "Talk, show of hands")
callout("Key message", ["A semantic layer exists so that the right answer is also the default answer."])
para("**Hook.** Ask: “What did we spend on shipping last year?” Show two analysts' answers on slide 2: "
     "**224,229** and **560,729**. Both wrote valid SQL against the same warehouse. Ask the room to guess the cause "
     "before you continue. The answer comes in Block 3: one analyst joined order headers to order lines and summed a "
     "header-level amount (a fanout).")
para("**Objectives and agenda (slides 3–4).** Read the five objectives aloud and point out that each block ends "
     "with something participants can reproduce in the lab. Announce the in-class exercise at minute 25 so laptops are open.")

# ---- Block 1
h("Block 1: Why a semantic layer", 2)
block_meta("0:05–0:15", "5–7", "Talk")
callout("Key message", ["BW gave you a semantic layer for free. In the cloud you must build it deliberately, "
                        "and in Looker you build it in code (LookML)."])
para("**Talking points**")
bullet("A semantic layer holds the business definitions (what *revenue*, *booked* and *active customer* mean), "
       "the join paths and the access rules, **once**, between the warehouse and every consumer.")
bullet("SAP BW had one built in: InfoObjects, InfoProviders and BEx query definitions. A cloud warehouse such as BigQuery "
       "has none by default, so every dashboard tool and analyst re-implements the definitions.")
bullet("Looker does not store data. It generates SQL against BigQuery at query time and caches results. "
       "The cost model is therefore BigQuery compute (bytes scanned or slots) plus the Looker licence.")
bullet("**Product family (slide 6):** Looker (Google Cloud core) is the governed platform. Looker Studio is "
       "self-service reporting, with no semantic layer unless it connects to a Looker model; Studio Pro licences are "
       "included for Looker users. Looker Reports brings Studio-style authoring inside Looker on governed models.")
bullet("**Architecture (slide 7):** SAP sources reach BigQuery through SAP BDC Connect (zero-copy), the BigQuery "
       "Connector for SAP, Datasphere replication flows or Cortex Framework data models. Looker sits on BigQuery and "
       "serves dashboards, Google Sheets (Connected Sheets), Studio/Reports, embedded analytics, Conversational "
       "Analytics and external BI tools.")
callout("Check for understanding", ["“When a Looker dashboard tile runs, where is the data read from?” "
                                    "Expected: from BigQuery, through SQL that Looker generates (or from Looker's "
                                    "query cache if a fresh result exists)."], fill="EAF6F3", label_color=RGBColor(0x1F, 0x8A, 0x78))

# ---- Block 2
h("Block 2: The BW / BEx → Looker concept map", 2)
block_meta("0:15–0:25", "8–11", "Talk, quiz")
callout("Key message", ["A BEx query bundles two things that Looker separates: the governed field set (the "
                        "**Explore**) and the layout with filter values (a **Look** or dashboard tile). That "
                        "separation is why one Explore can replace dozens of BEx queries."])
para("**Talking points**")
bullet("**InfoArea** is only a folder; it maps to project folders and content folders, not to a model.")
bullet("**InfoProvider** (ADSO, CompositeProvider) maps to a BigQuery table plus a LookML **view**. A CompositeProvider "
       "join becomes an **explore** with `join:` blocks; a union becomes a derived table or BigQuery view with `UNION ALL`.")
bullet("**Characteristic** maps to a dimension, **key figure** to a measure, **navigational attribute** to a dimension "
       "of a joined view, and **time characteristics** to one `dimension_group` of `type: time`.")
bullet("**Query constructs (slide 10):** RKF becomes a measure with `filters:`; CKF a measure of `type: number`; variables "
       "become filters, `always_filter` or `parameter` + Liquid; analysis authorizations become user attributes + "
       "`access_filter`; RRI becomes `link:` and drill fields.")
bullet("**No equivalent:** the BEx cell editor, BW-IP / BPC planning and write-back. Say this early: it protects the "
       "migration from false promises.")
para("**Quiz (slide 11), 2 minutes.** Ask participants to call out where each item lives in Looker:")
table(["BW object", "Answer"], [
    ["Restricted key figure “Revenue Complete”", "Measure with `filters: [status: \"Complete\"]` in the view"],
    ["Analysis authorization on region", "User attribute + `access_filter` on the explore"],
    ["Free characteristic “Brand”", "A dimension exposed in the explore field picker (curated with `fields:`)"],
    ["Query variable “Current fiscal year”", "Relative date filter or `always_filter` default (e.g. “this fiscal year”)"],
], [6.6, CONTENT_W - 6.6], size=9.5)
callout("Common misconceptions", [
    "- “Looker Studio is the new BEx.” Studio has no semantic layer of its own; governed definitions live in LookML.",
    "- “One BEx query = one Explore.” Usually many BEx queries collapse into one Explore with saved Looks.",
], fill="FDF3E4", label_color=RGBColor(0xB8, 0x6E, 0x00))

# ---- Block 3
h("Block 3: LookML core and the fanout trap", 2)
block_meta("0:25–0:40", "12–16", "Demo (4 min), in-class exercise (8 min), debrief (3 min)")
callout("Key message", ["Every view needs a primary key and every join a correct relationship. Only then can Looker "
                        "keep totals correct when joins multiply rows."])
para("**Anatomy (slides 12–13).** Show the three file types and walk through one explore:")
code('''# models/sales.model.lkml
connection: "bq_learning"
include: "/views/*.view.lkml"

explore: order_items {                       # ~ the governed part of a BEx query
  sql_always_where: ${order_items.status} NOT IN ('Cancelled','Returned') ;;
  join: orders {
    type: left_outer
    relationship: many_to_one                # many items -> one order header
    sql_on: ${order_items.order_id} = ${orders.id} ;;
  }
}

# views/orders.view.lkml
view: orders {
  sql_table_name: `bigquery-public-data.thelook_ecommerce.orders` ;;
  dimension: id { primary_key: yes  type: number  sql: ${TABLE}.order_id ;; }
  measure: total_shipping { type: sum  sql: ${TABLE}.shipping_cost ;; }
}''')
para("Point out `type:` (left_outer, inner, …) versus `relationship:` (cardinality). Confusing the two was one of the "
     "most frequent errors in the original roadmap.")
para("**Fanout (slide 14).** Draw one order with three items on the board. A shipping cost of 10 on the header "
     "appears on three joined rows; `SUM` returns 30. Nothing errors; the number is just wrong.")
para("**In-class exercise E02 (slide 15), 8 minutes.** Participants run Exercise 2 in DuckDB (handout in section 4). "
     "Walk the room. Most will find the inflated value within 3 minutes. Push the fast ones to the symmetric-aggregate fix.")
para("**Debrief (slide 16), 3 minutes.** Reveal the numbers:")
table(["Measure", "Value", "Comment"], [
    ["Shipping, header grain (truth)", "224,229.27", "One row per order"],
    ["Shipping after join to items", "560,729.25", "Inflated × 2.501 = average items per order"],
    ["Fix A: aggregate at own grain", "224,229.27", "What a derived table / PDT does"],
    ["Fix B: symmetric aggregate", "224,229.27", "`SUM(DISTINCT pk·10⁹ + cents) − SUM(DISTINCT pk·10⁹)`"],
], [6.0, 3.0, CONTENT_W - 9.0], size=9.5)
para("Explain that Looker writes Fix B automatically, using a hash of the primary key, whenever a measure sits on the "
     "“one” side of a join that fans out. It can do so only if the primary key is declared and the "
     "relationship is right. A wrong `relationship: one_to_one` silently disables the protection.")
callout("Check for understanding", ["“You join `customers` (one row per customer) to `orders`. Which measures "
                                    "are at risk?” Expected: every `sum`/`average` defined in `customers`, such as "
                                    "credit limit, unless `customers` has a primary key."], fill="EAF6F3", label_color=RGBColor(0x1F, 0x8A, 0x78))

# ---- Block 4
h("Block 4: Translating the hard BEx constructs", 2)
block_meta("0:40–0:55", "17–21", "Talk with mini-demos (E03, E05, E07)")
callout("Key message", ["Most BEx logic translates. But the semantics of aggregation (ratio of sums, exception "
                        "aggregation, stock) must be designed explicitly, because SQL will not do it for you."])
h("RKF, CKF and the ratio of sums (slide 17)", 3)
code('''measure: revenue {                     # basic key figure
  type: sum
  sql: ${net_value} ;;
}
measure: revenue_complete {            # RKF
  type: sum
  sql: ${net_value} ;;
  filters: [status: "Complete"]
}
measure: cogs {
  type: sum
  sql: ${cost_value} ;;
}
measure: gross_margin_pct {            # CKF: ratio of sums
  type: number
  sql: (${revenue} - ${cogs}) / NULLIF(${revenue}, 0) ;;
  value_format_name: percent_1
}''')
para("Demo E03: the average of line margins is **41.32 %**, the ratio of sums is **43.98 %**. Finance reports the "
     "second. In BW the OLAP engine computed CKFs after aggregation; in SQL the order of operations is yours to get right.")
h("Exception aggregation (slide 18)", 3)
para("Three “averages” from the same 2025 data: **534.86** (average monthly revenue per active customer, the "
     "BW exception aggregation over customer × month), **159.99** (revenue / customers / 12 calendar months) and "
     "**179.26** (average order line). In LookML, build a derived table at the reference grain (customer × month), "
     "persist it as a PDT, and average on top.")
h("Hierarchies (slide 19)", 3)
para("Looker has no hierarchy-node object. Flatten parent-child hierarchies into level columns with a recursive CTE, "
     "fill down short branches (UK, Brazil, Japan, Australia and India are leaves at level 3), and drill with "
     "`drill_fields`. Add lost features (time-dependent hierarchies, posted nodes, expand-to-level) to the migration "
     "risk register.")
h("Non-cumulative key figures (slide 20)", 3)
para("Summing daily stock balances over December 2025 gives **2,264,947** units, which is meaningless. The closing "
     "stock is **73,650** and the average daily stock is **73,063**. Model stock as a daily snapshot table with an "
     "`is_period_end` flag, and only ever sum across products, never across days.")
h("Currency translation and variables (slide 21)", 3)
para("Join an FX-rate table on date and currency, and let a `parameter` choose the target currency (BEx currency "
     "translation type plus variable). Parameters and Liquid (`{% parameter %}`, `{% if %}`) replace formula and text "
     "variables. In the lab, Superset's Jinja plays this role: with `ccy = EUR`, January 2025 revenue is **372,957.16**.")
callout("Common misconceptions", [
    "- “`type: average` on a ratio column is fine.” It is the average of ratios: wrong for margins and prices.",
    "- “LAG(x, 12) gives last year.” Only if no month is missing; 236 of 240 products have gaps. Join on the date.",
], fill="FDF3E4", label_color=RGBColor(0xB8, 0x6E, 0x00))

# ---- Block 5
h("Block 5: Operating the semantic layer", 2)
block_meta("0:55–1:05", "22–24", "Talk, live demo of the reconciliation tests")
callout("Key message", ["A semantic layer is production-ready when security is declared in the model, "
                        "performance is designed in, and reconciliation with the legacy numbers runs as automated tests."])
para("**Security layers (slide 22).** IAM controls sign-in to Looker (Google Cloud core); roles (permission set + "
     "model set) control capabilities; user attributes + `access_filter` restrict rows (the analysis-authorization "
     "equivalent); `access_grant` hides fields; folder permissions protect content. In the lab, Superset Row Level "
     "Security emulates `access_filter`, including a rule driven by a user-attribute table through `current_username()`.")
para("**Performance (slide 23).** Partition pruning reads 1 of 3 yearly partitions instead of all 3; in BigQuery that "
     "is the bill, because cost follows bytes scanned. An aggregate table returns the same 2025 revenue "
     "(**5,665,732.16**) from far fewer rows. But distinct counts do not roll up: summing monthly × category "
     "distinct orders gives **27,957** against **12,567** true distinct orders. Looker's aggregate awareness knows "
     "this rule; hand-built rollups often do not.")
para("**Reconciliation as tests (slide 24), live demo.** Run:")
code("python run_tests.py tests/E11_reconciliation_naive.sql")
para("Result: **1 passed, 4 failed**. FY2024 is off by **+1,036.34**, and APAC in January 2025 by **−118.20**. Ask the "
     "room for hypotheses. Root cause: BW posted on the CET calendar date, while the lake stores UTC timestamps. "
     "Orders created between 23:00 and 24:00 UTC belong to the next day in BW. Fix it **in the model** (a "
     "`posting_date_cet` dimension), not in each query. The fixed test passes 5 of 5. Note that the EMEA cut passed "
     "even in the naive run: one passing cut proves little, so choose cuts that cross period boundaries.")

# ---- Block 6
h("Block 6: Migration method, SAP data path and AI", 2)
block_meta("1:05–1:10", "25–26", "Talk")
callout("Key message", ["Do not port BEx queries one by one. Inventory, retire, cluster into a few Explores, then "
                        "reconcile. AI on top of Looker is only as good as the model's names and descriptions."])
bullet("**Seven steps:** (1) inventory queries with BW usage statistics; (2) retire unused ones, often 40–60 %; "
       "(3) cluster the rest into a few Explores; (4) map with the concept table; (5) reconcile with tests; "
       "(6) run in parallel; (7) cut over by user group.")
bullet("**SAP data path:** SAP BDC Connect for BigQuery (zero-copy), Cortex Framework v7 data models (Dataform-orchestrated, "
       "incremental by default), BigQuery Connector for SAP, Datasphere replication flows.")
bullet("**AI:** Gemini in Looker and Conversational Analytics (generally available, also through an API) generate "
       "queries against governed Explores. Field labels and descriptions act as prompts: curate them.")
bullet("**Out of scope for Looker:** planning (BW-IP/BPC), write-back, the BEx cell editor.")

# ---- Wrap-up
h("Wrap-up: takeaways, exit ticket, homework", 2)
block_meta("1:10–1:15", "27–29", "Discussion")
para("**Five takeaways (slide 27):**")
for t in [
    "The semantic layer is the product: define once, in code, under version control.",
    "Primary keys and relationships are not optional; they are what keeps totals correct.",
    "Design aggregation semantics explicitly: ratio of sums, exception aggregation, stock.",
    "Security, performance and reconciliation tests belong in the model, not in each report.",
    "Migrate by rationalising, not by porting; say clearly what Looker does not do.",
]:
    bullet(t)
para("Hand out the exit ticket (section 5) and introduce the lab (section 6 and slide 29).")

# =====================================================================================
# 4. HANDOUT
# =====================================================================================
page_break()
h("4. In-class exercise handout: Exercise 2, fanout", 1)
para("**Time:** 8 minutes, in pairs. **Database:** `data/lab.duckdb` (built with `python build_lab.py`).")
para("**Context.** Shipping cost is stored once per order on the order header (`thelook.orders`). Order lines "
     "are in `thelook.order_items`. “Booked” means status not in Cancelled or Returned.")
table(["Step", "Task", "Write your result"], [
    ["1", "Sum `shipping_cost` from `thelook.orders` for booked orders.", ""],
    ["2", "Join `orders` to `order_items` on `order_id` and sum `shipping_cost` again.", ""],
    ["3", "Divide step 2 by step 1. What business quantity is this ratio?", ""],
    ["4", "Fix A: aggregate shipping per order and revenue per item separately, then combine.", ""],
    ["5", "Fix B (stretch): reproduce Looker's symmetric aggregate with `SUM(DISTINCT …)` on a key-based offset.", ""],
], [1.2, 10.4, 5.0], size=10)
code('''-- Step 2 starter
SELECT SUM(o.shipping_cost)
FROM thelook.orders o
JOIN thelook.order_items i ON i.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled', 'Returned');''', size=9)
callout("Discussion question", ["In LookML you never write Fix B yourself. Which two declarations must be correct for "
                                "Looker to generate it, and what happens if one is wrong?"])

# =====================================================================================
# 5. EXIT TICKET
# =====================================================================================
h("5. Exit ticket and answer key", 1)
table(["#", "Question", "Expected answer"], [
    ["1", "A BEx query has a restricted key figure “Revenue, Complete orders” and a calculated key figure "
          "“Margin %”. Write the LookML measure types for each.",
     "RKF: `type: sum` with `filters: [status: \"Complete\"]`. CKF: `type: number` with "
     "`(${revenue} - ${cogs}) / NULLIF(${revenue}, 0)`, a ratio of sums."],
    ["2", "Your Looker total is 2.5 times the BEx total after adding a join. Name the problem and the two "
          "declarations to check.",
     "Fanout. Check `primary_key` on every view and `relationship` on the join (e.g. many_to_one)."],
    ["3", "Looker and BEx disagree only on cuts that touch period boundaries. Give one likely cause and where to fix it.",
     "Time zone or posting-date definition (UTC vs local date), or fiscal-year offset. Fix in the model with a "
     "dimension for the BW posting date, then encode the cut as a test."],
], [0.8, 7.6, 8.2], size=9.5)

# =====================================================================================
# 6. HOMEWORK
# =====================================================================================
h("6. Homework: the lab kit", 1)
para("The lab emulates the course stack locally: DuckDB plays BigQuery, SQL views play LookML explores, and Apache "
     "Superset plays Looker / Looker Studio for datasets, metrics, Jinja parameters, row-level security and "
     "dashboards. Everything runs offline. Setup is in `lab/README.md`, the tasks are in `lab/LAB_WORKBOOK.md`, and "
     "reference solutions are in `lab/solutions/`.")
table(["#", "Exercise", "Phase", "Time", "Checkpoint (verified)"], [
    ["1", "Warm-up: a BEx query as SQL", "0", "20 min", "Jan 2025 revenue 387,756.10; 880 orders"],
    ["2", "Fanout and symmetric aggregates (in class)", "2", "8 min", "224,229.27 vs 560,729.25"],
    ["3", "RKF, CKF, ratio of sums; Superset metrics", "2", "30 min", "Margin 41.32 % (wrong) vs 43.98 %"],
    ["4", "Fiscal year and YoY by date join", "2", "30 min", "Jan 2025 vs Jan 2024: +118.6 %"],
    ["5", "Exception aggregation via a PDT", "3", "30 min", "534.86 per customer-month"],
    ["6", "Unbalanced hierarchy, ROLLUP, Sunburst", "3", "30 min", "EMEA 2,289,575.18"],
    ["7", "Non-cumulative stock", "3", "30 min", "Dec 2025 closing stock 73,650"],
    ["8", "Currency translation; Jinja parameters", "3", "40 min", "2025 in EUR 5,279,721.31"],
    ["9", "Row/column security (Superset RLS)", "5", "30 min", "anna sees EMEA only"],
    ["10", "Partition pruning; aggregate tables", "5", "30 min", "1 of 3 files read; 27,957 vs 12,567"],
    ["11", "Reconciliation as regression tests", "3 / 5", "40 min", "Naive 1 pass / 4 fail → fixed 5 / 0"],
    ["12", "Dashboard (Looker Studio emulation)", "4", "60 min", "Dashboard export + screenshot"],
], [0.8, 6.4, 1.3, 1.6, 6.5], size=9)

h("7. What the emulation covers, and what it does not", 1)
table(["Google Cloud / Looker", "Lab equivalent", "Fidelity"], [
    ["BigQuery dataset `thelook_ecommerce`", "DuckDB schema `thelook` (MD5-seeded, identical on every machine)", "High for SQL; no slots or bytes billing"],
    ["LookML explore and measures", "View `sem.order_items_explore` + Superset dataset metrics", "Good; joins are fixed in a view"],
    ["Symmetric aggregates", "Written by hand (Exercise 2, Fix B)", "Concept only; not automatic"],
    ["Liquid parameters", "Superset Jinja (`{{ ccy }}`, `{% if %}`)", "Good"],
    ["access_filter / user attributes", "Superset RLS, incl. `current_username()`", "Good (verified)"],
    ["access_grant", "Column-restricted view / dataset", "Coarser: per dataset"],
    ["PDT, aggregate awareness", "`CREATE TABLE AS`; manual aggregate table", "No automatic routing"],
    ["Partitioned tables", "Hive-partitioned Parquet", "Same pruning idea"],
    ["LookML `test:`", "`run_tests.py` + SQL assertions", "Good"],
    ["Looker dashboards / Studio", "Superset dashboards, native filters, drill", "Good for consumption"],
    ["Gemini / Conversational Analytics; IAM; Git dev mode", "Not emulated", "Covered conceptually"],
], [5.4, 6.6, 4.6], size=9)

# =====================================================================================
# 8. GLOSSARY
# =====================================================================================
h("8. Glossary: BW / BEx → Looker", 1)
table(["SAP BW / BEx", "Looker / Google Cloud"], [
    ["InfoArea", "Project and content folders (organizational only)"],
    ["InfoProvider (ADSO)", "BigQuery table + LookML view with a `primary_key`"],
    ["CompositeProvider (join / union)", "Explore with joins / derived table with `UNION ALL`"],
    ["Characteristic; navigational attribute", "Dimension; dimension of a joined view"],
    ["Time characteristics; fiscal year variant", "`dimension_group: { type: time }`; `fiscal_month_offset`"],
    ["Key figure; RKF; CKF", "Measure; measure with `filters:`; measure `type: number`"],
    ["Exception aggregation", "Derived table (PDT) at the reference grain"],
    ["Non-cumulative key figure", "Snapshot table + period-end logic"],
    ["Hierarchy", "Flattened level columns + `drill_fields`"],
    ["Variables (user entry / exit / formula)", "Filters, `always_filter`, relative dates, `parameter` + Liquid"],
    ["Analysis authorizations", "User attributes + `access_filter`; `access_grant`"],
    ["RRI", "`link:`, drill fields, dashboard links"],
    ["Aggregates / BWA; OLAP cache", "PDTs, `aggregate_table`, BigQuery partitioning; datagroups and cache"],
    ["Transports", "Development Mode → Git branch → pull request → deploy"],
    ["Analysis for Office; Broadcaster", "Connected Sheets for Looker; schedules, alerts, Action Hub"],
    ["Planning (IP/BPC), cell editor", "No Looker equivalent"],
], [6.6, CONTENT_W - 6.6], size=9.5)

h("9. References", 1)
for ref in [
    "Looker documentation: LookML reference; “Symmetric aggregates”; “Aggregate awareness”; "
    "“Looker (Google Cloud core) access control”. cloud.google.com/looker/docs",
    "Google Cloud IAM: Looker roles and permissions. cloud.google.com/iam/docs/roles-permissions/looker",
    "Google Cloud blog: Conversational Analytics in Looker is generally available; Looker updates at Next '26.",
    "Google Cloud Cortex Framework documentation and release notes (v7). cloud.google.com/solutions/cortex",
    "Apache Superset documentation: SQL templating (Jinja), Row Level Security, native filters. superset.apache.org",
    "DuckDB documentation: recursive CTEs, QUALIFY, Parquet partitioned writes. duckdb.org/docs",
    "Course material: Looker Learning Roadmap v2 (Assessment and Enhanced Version), December 2026.",
]:
    bullet(ref)

doc.save(OUT)
print("saved", OUT)
