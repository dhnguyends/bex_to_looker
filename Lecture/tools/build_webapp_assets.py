"""Build the web app's content files: lecture notes HTML, slide images + speaker notes, lab files.

usage: python build_webapp_assets.py <lecture_dir> <scratch_out_dir> <webapp_dir>
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown
from PIL import Image
from pptx import Presentation

LECT, OUT, APP = (Path(a) for a in sys.argv[1:4])
SCRATCH = Path(__file__).parent
(APP / "slides").mkdir(parents=True, exist_ok=True)
(APP / "files").mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ 1. lecture notes -> HTML
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def rich(text):
    out = []
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            out.append(f"<b>{html.escape(part[2:-2])}</b>")
        elif part.startswith("`"):
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"<i>{html.escape(part[1:-1])}</i>")
        else:
            out.append(html.escape(part))
    return "".join(out)


H, TOC, LIST = [], [], {"kind": None}


def close_list():
    if LIST["kind"]:
        H.append(f"</{LIST['kind']}>")
        LIST["kind"] = None


def slug(t):
    return "n-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]


class Dummy:
    def __getattr__(self, k):
        return self

    def __call__(self, *a, **k):
        return self

    def __setattr__(self, k, v):
        pass


class FakeDoc:
    def add_paragraph(self, text=None, style=None):
        if style == "Title":
            close_list(); H.append(f'<h1 class="ntitle">{html.escape(text)}</h1>')
        return Dummy()


def f_para(text, size=None, color=None, align=None, after=None, bold=False):
    close_list()
    if bold and size == 10:          # cover kicker: dropped
        return Dummy()
    cls = ' class="sub"' if size and size >= 16 else ' class="lead"' if size and size >= 11.5 else ""
    H.append(f"<p{cls}>{rich(text)}</p>")
    return Dummy()


def f_list(kind):
    def add(text, level=1):
        if LIST["kind"] != kind:
            close_list(); H.append(f"<{kind}>"); LIST["kind"] = kind
        H.append(f"<li>{rich(text)}</li>")
        return Dummy()
    return add


def f_h(text, level):
    close_list()
    tag = {1: "h2", 2: "h3", 3: "h4"}[level]
    i = slug(text)
    if level <= 2:
        TOC.append({"id": i, "t": text, "l": level})
    H.append(f'<{tag} id="{i}">{html.escape(text)}</{tag}>')
    return Dummy()


def f_table(headers, rows, widths=None, size=None, header_fill=None, zebra=True, first_col_bold=False):
    close_list()
    th = "".join(f"<th>{html.escape(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{'<br>'.join(rich(l) for l in str(c).split(chr(10)))}</td>" for c in r) + "</tr>" for r in rows)
    H.append(f'<div class="scroll"><table class="nt stack"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')


def f_callout(label, lines, fill=None, label_color=None, size=None):
    close_list()
    # not "key": the page already uses .key for the trail legend's dots
    kind = {"Check for understanding": "check", "Common misconceptions": "warn"}.get(label, "keymsg")
    parts, items = [], []
    for ln in lines:
        if ln.startswith("- "):
            items.append(f"<li>{rich(ln[2:])}</li>")
        else:
            parts.append(f"<p>{rich(ln)}</p>")
    lst = f"<ul>{''.join(items)}</ul>" if items else ""
    H.append(f'<div class="callout {kind}"><b>{html.escape(label)}</b>{"".join(parts)}{lst}</div>')


def f_code(text, size=None):
    close_list()
    H.append(f'<pre class="ncode"><code>{html.escape(text.strip(chr(10)))}</code></pre>')


def f_meta(time, slides, method):
    close_list()
    H.append(f'<p class="meta"><span><b>Time</b> {html.escape(time)}</span><span><b>Slides</b> {html.escape(slides)}</span>'
             f'<span><b>Method</b> {html.escape(method)}</span></p>')


src = (SCRATCH / "build_notes.py").read_text(encoding="utf-8")
body = src[src.index("# COVER"):src.index("doc.save(OUT)")]
ns = dict(doc=FakeDoc(), para=f_para, bullet=f_list("ul"), numbered=f_list("ol"), h=f_h, table=f_table, callout=f_callout,
          code=f_code, block_meta=f_meta, page_break=lambda: None, RGBColor=lambda *a: None, VIOLET=None, MUTED=None,
          CONTENT_W=16.6, INK_HEX="", TINT_HEX="")
exec(compile("\n".join(l for l in body.splitlines() if not l.startswith("# ===")), "notes", "exec"), ns)
close_list()
notes = {"html": "\n".join(H), "toc": TOC}

# ------------------------------------------------------------------ 2. slides: images + speaker notes
pdf_imgs = sorted((OUT / "hires").glob("s-*.png"))
deck = []
prs = Presentation(str(OUT / "Looker_Lecture_Slides.pptx"))
for n, (slide, png) in enumerate(zip(prs.slides, pdf_imgs), 1):
    img = Image.open(png).convert("RGB")
    name = f"slides/s{n:02d}.webp"
    img.save(APP / name, "WEBP", quality=82, method=6)
    title = slide.shapes.title.text_frame.text if slide.shapes.title is not None else f"Slide {n}"
    note = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    deck.append({"n": n, "title": title, "notes": note, "img": name, "w": img.width, "h": img.height})

# ------------------------------------------------------------------ 3. lab files
LAB = LECT / "lab"
ORDER = ["README.md", "LAB_WORKBOOK.md", "build_lab.py", "sql/00_build_lab.sql"]
files = [p for p in LAB.rglob("*") if p.is_file() and "data" not in p.relative_to(LAB).parts and "__pycache__" not in p.parts]
rel = lambda p: p.relative_to(LAB).as_posix()
files.sort(key=lambda p: (ORDER.index(rel(p)) if rel(p) in ORDER else 99, rel(p)))
GROUP = {"solutions": "Solutions", "tests": "Tests", "superset": "Superset (Docker)", "instructor": "Instructor", "sql": "Start here",
         "google": "Google Cloud (BigQuery + Looker)"}
lab = []
for p in files:
    r = rel(p)
    text = p.read_text(encoding="utf-8-sig")
    top = r.split("/")[0] if "/" in r else ""
    grp = GROUP.get(top, "Start here" if r in ORDER else "Scripts")
    fid = re.sub(r"[^a-z0-9]+", "-", Path(r).stem.lower()).strip("-")
    if top == "solutions":
        fid = "sol-" + fid.split("-")[0]
    elif top == "tests":
        fid = "test-" + fid
    elif top == "google":
        fid = "g-" + fid
    entry = {"id": fid, "path": r, "group": grp, "text": text}
    if p.suffix == ".md":
        sys.path.insert(0, str(SCRATCH))
        from lab_pairs import md  # noqa: E402
        entry["html"] = md(text)
    lab.append(entry)

sys.path.insert(0, str(SCRATCH))
from lab_pairs import build as build_pairs  # noqa: E402

exercises = build_pairs(LAB)
ids = {e["id"] for e in lab}
assert all(x["open"]["sql_id"] in ids for x in exercises), "missing solution file"
assert len(ids) == len(lab), "duplicate lab file id"
(APP / "content.json").write_text(json.dumps({"notes": notes, "deck": deck, "lab": lab, "exercises": exercises},
                                             ensure_ascii=False), encoding="utf-8")
for f in ("Looker_Lecture_Slides.pptx", "Looker_Lecture_Notes.docx"):
    shutil.copy(LECT / f, APP / "files" / f)
print("notes html", len(notes["html"]), "toc", len(TOC), "| slides", len(deck), "| lab files", len(lab), "| exercises", len(exercises),
      "| content.json", (APP / "content.json").stat().st_size)
print([(e["id"], e["group"]) for e in lab])
