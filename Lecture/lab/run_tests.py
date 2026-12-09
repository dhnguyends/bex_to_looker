"""Reconciliation test runner (the DuckDB stand-in for Looker's "Run LookML Tests").

Usage:  python run_tests.py tests/E11_reconciliation_naive.sql [--db data/lab.duckdb] [--tolerance 0.01]

The SQL file may contain several statements; the LAST one must return the columns
test_cut, region, expected, actual. Exit code 0 = all pass, 1 = at least one failure.
"""
import argparse
import pathlib
import sys
from decimal import Decimal

import duckdb

HERE = pathlib.Path(__file__).resolve().parent

parser = argparse.ArgumentParser()
parser.add_argument("sql_file")
parser.add_argument("--db", default=str(HERE / "data" / "lab.duckdb"))
parser.add_argument("--tolerance", type=Decimal, default=Decimal("0.01"))
args = parser.parse_args()

con = duckdb.connect(args.db)
statements = con.extract_statements(pathlib.Path(args.sql_file).read_text(encoding="utf-8-sig"))
for stmt in statements[:-1]:
    con.execute(stmt)
rows = con.execute(statements[-1]).fetchall()

failures = 0
print(f"{'RESULT':<7} {'TEST CUT':<44} {'REGION':<7} {'EXPECTED (BEx)':>15} {'ACTUAL':>15} {'DIFF':>11}")
for test_cut, region, expected, actual in rows:
    if actual is None:
        ok, diff = False, None
    else:
        diff = Decimal(str(actual)) - Decimal(str(expected))
        ok = abs(diff) <= args.tolerance
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL':<7} {test_cut:<44} {region or '-':<7} {expected:>15,.2f} "
          f"{(actual if actual is not None else float('nan')):>15,.2f} {('n/a' if diff is None else f'{diff:,.2f}'):>11}")
print(f"\n{len(rows) - failures} passed, {failures} failed")
sys.exit(1 if failures else 0)
