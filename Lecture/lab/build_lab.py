"""Build the lab database: python build_lab.py [path/to/lab.duckdb]

Needs only the `duckdb` Python package (pip install duckdb).
"""
import pathlib
import sys

import duckdb

HERE = pathlib.Path(__file__).resolve().parent
db_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data" / "lab.duckdb"
db_path.parent.mkdir(parents=True, exist_ok=True)

sql = (HERE / "sql" / "00_build_lab.sql").read_text(encoding="utf-8-sig")
con = duckdb.connect(str(db_path))
con.execute(sql)
for name, n in con.execute(
    """SELECT 'customers', COUNT(*) FROM thelook.customers
       UNION ALL SELECT 'products', COUNT(*) FROM thelook.products
       UNION ALL SELECT 'orders', COUNT(*) FROM thelook.orders
       UNION ALL SELECT 'order_items', COUNT(*) FROM thelook.order_items
       UNION ALL SELECT 'stock_movements', COUNT(*) FROM thelook.stock_movements
       UNION ALL SELECT 'fx_rates', COUNT(*) FROM bw_lab.fx_rates"""
).fetchall():
    print(f"{name:<16}{n:>8,}")
con.close()
print(f"Built {db_path}")
