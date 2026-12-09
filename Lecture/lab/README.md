# BEx → LookML Lab Kit (DuckDB + Apache Superset)

This kit emulates the Google Cloud / Looker stack of the course on a laptop, free and offline. You practise the *concepts* (semantic layer, fanout, BEx translation patterns, security, performance and reconciliation) without a BigQuery project or a Looker licence.

| On Google Cloud (course roadmap) | In this lab | How faithful? |
|---|---|---|
| BigQuery dataset `thelook_ecommerce` | DuckDB schema `thelook` (synthetic, deterministic) | Same star-schema shape; SQL dialect very close (`QUALIFY`, `GROUP BY ALL`, `WITH RECURSIVE`, window functions) |
| BigQuery scratch dataset for PDTs | DuckDB schema `looker_scratch` | Same idea: materialised derived tables |
| LookML explore (joins + fields) | View `sem.order_items_explore` + a Superset **dataset** | Joins are fixed in a view; Superset datasets hold metrics and calculated columns |
| LookML measures (`type: sum`, `filters:`, `type: number`) | Superset dataset **metrics** (SQL expressions) | Close; no symmetric aggregates (you write the fix yourself, Exercise 2) |
| Liquid `parameter` / templated filters | Superset **Jinja** templating (`{{ ccy }}`, `{% if %}`) | Close |
| `access_filter` + user attributes | Superset **Row Level Security** (incl. Jinja `current_username()`) | Close |
| `access_grant` on fields | A column-restricted dataset/view | Coarser (per dataset, not per field) |
| PDT / aggregate awareness | `CREATE TABLE AS` / an aggregate table | No automatic query routing: you choose the table |
| Partitioned BigQuery table | Hive-partitioned Parquet (`PARTITION_BY`) | Same pruning idea; DuckDB counts files, BigQuery bills bytes |
| LookML data tests (`test:`) | `run_tests.py` + SQL assertion files | Close |
| Looker dashboards / Looker Studio | Superset dashboards, native filters, cross-filters, drill-by | Close for consumption; no LookML-as-code dashboards |
| Git + Development Mode | Git on these SQL files; Superset export/import (YAML) | Manual |

**What the lab cannot emulate:** symmetric aggregates done *automatically*, aggregate awareness routing, Looker's IAM integration, Gemini / Conversational Analytics, and Looker's in-tool Git workflow. The lecture covers these conceptually.

---

## 1. Quick start: DuckDB only (≈ 5 minutes)

Requirements: Python 3.9+ **or** the DuckDB CLI (https://duckdb.org). Keep the lab folder on a **local disk**: DuckDB cannot list folders on some network shares (SMB), which breaks Exercise 10.

```powershell
pip install duckdb
python build_lab.py                       # creates data/lab.duckdb (≈ 3 MB)
```
or with the CLI:
```powershell
New-Item -ItemType Directory -Force data
duckdb data/lab.duckdb -c ".read sql/00_build_lab.sql"
```

Open a SQL shell (`duckdb data/lab.duckdb`) or any SQL client (DBeaver, VS Code + DuckDB extension) and follow **LAB_WORKBOOK.md**.

Expected row counts: customers 3,000 · products 240 · orders 25,000 · order_items 62,579 · stock_movements 54,630 · fx_rates 8,768. The data is generated from MD5 hashes, not `random()`, so everyone gets identical numbers on any DuckDB version.

## 2. Superset (the "Looker Studio" of the lab)

Requirements: Docker Desktop.

```powershell
cd lab
docker compose -f superset/docker-compose.yml up -d --build
docker compose -f superset/docker-compose.yml exec superset /app/lab/init.sh     # first start only
```
Open http://localhost:8088 and log in as **admin / admin**. The database **BW Lab (DuckDB)** is already registered (read-only).

- Port 8088 busy? Run `$env:SUPERSET_PORT="8099"` before `up`, then open http://localhost:8099.
- The image builds its **own** copy of the lab database with its own DuckDB version. DuckDB files written by a newer DuckDB cannot be opened by an older one, so never mount your laptop's `lab.duckdb` into the container.
- Feature flags enabled in `superset/superset_config.py`: Jinja templating, cross-filters, drill-to-detail, drill-by, dashboard RBAC.
- Stop: `docker compose -f superset/docker-compose.yml down` (add `-v` to also delete dashboards and users).

Verified on Superset **6.1.0** and **5.0.0** with duckdb 1.5.6 / duckdb-engine 0.17: connection, SQL Lab with Jinja parameters, dataset metrics, and row-level security (static and user-attribute-based).

## 3. Folder map

| Path | Content |
|---|---|
| `sql/00_build_lab.sql` | Builds every schema, table and the starter semantic view |
| `build_lab.py` | Runs the build script from Python |
| `LAB_WORKBOOK.md` | The 12 exercises: tasks, hints, checkpoints |
| `solutions/E01…E12_*.sql` | Reference solutions (instructors: hand out after the session) |
| `tests/E11_reconciliation_naive.sql` | Reconciliation test that **fails on purpose** |
| `run_tests.py` | Test runner (`python run_tests.py tests/E11_reconciliation_naive.sql`) |
| `run_solutions.py` | Instructor tool: runs all solutions and writes `instructor/solutions_output.txt` |
| `instructor/solutions_output.txt` | Answer key (output of every solution statement) |
| `superset/` | Dockerfile, compose file, config, init script |
| `google/` | **Google Cloud track**: the same exercises on BigQuery + Looker (export and load scripts, BigQuery SQL, a LookML project). See `google/README.md` |
