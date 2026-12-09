"""Instructor tool: run every solution file in order and print each statement's result.

Usage:  python run_solutions.py [--db data/lab.duckdb] [--out solutions_output.txt]
Run from the lab/ folder (E10 writes Parquet files to data/order_items_parquet/).
"""
import argparse
import os
import pathlib

import duckdb

HERE = pathlib.Path(__file__).resolve().parent
os.chdir(HERE)

parser = argparse.ArgumentParser()
parser.add_argument("--db", default="data/lab.duckdb")
parser.add_argument("--out", default="instructor/solutions_output.txt")
args = parser.parse_args()

con = duckdb.connect(args.db)
lines = []
for path in sorted((HERE / "solutions").glob("E*.sql")):
    lines.append(f"\n{'=' * 100}\n{path.name}\n{'=' * 100}")
    for i, stmt in enumerate(con.extract_statements(path.read_text(encoding="utf-8-sig")), 1):
        cur = con.execute(stmt.query)
        if cur.description is None:
            lines.append(f"-- statement {i}: OK")
            continue
        cols = [d[0] for d in cur.description]
        rows = cur.fetchmany(40)
        if cols == ["Count"] or not rows and not cols:
            lines.append(f"-- statement {i}: OK")
            continue
        lines.append(f"-- statement {i}:")
        if cols and cols[-1] == "explain_value":
            plan = "\n".join(str(r[-1]) for r in rows)
            keep = [l for l in plan.splitlines() if "Total Time" in l or "Files" in l or "Rows" in l]
            lines.append("\n".join(keep)[:1500] or "(plan)")
            continue
        widths = [max(len(str(c)), *(len(f"{r[k]}") for r in rows)) if rows else len(str(c))
                  for k, c in enumerate(cols)]
        lines.append("  ".join(str(c).ljust(w) for c, w in zip(cols, widths)))
        for r in rows:
            lines.append("  ".join(f"{v}".ljust(w) for v, w in zip(r, widths)))
out = HERE / args.out
out.write_text("\n".join(lines), encoding="utf-8-sig")
print(f"All solution files ran. Output written to {out}")
