"""Render each PDF page to PNG at a fixed width: python pdf_to_png.py <pdf> <outdir> <width>"""
import sys
from pathlib import Path

import fitz  # PyMuPDF

pdf, outdir, width = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)
for old in outdir.glob("s-*.png"):
    old.unlink()
doc = fitz.open(pdf)
for i, page in enumerate(doc, 1):
    zoom = width / page.rect.width
    page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(outdir / f"s-{i:02d}.png")
print(len(doc), "pages")
