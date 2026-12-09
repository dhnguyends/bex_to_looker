# Google Cloud track: the same 12 exercises on BigQuery + Looker

The open-source lab (DuckDB + Superset) emulates Google Cloud. This folder runs the **real** stack on the **same data**, so the checkpoints match.

| Open stack (lab) | Google Cloud (this folder) |
|---|---|
| DuckDB schemas `thelook`, `bw_lab` | BigQuery datasets `thelook`, `bw_lab` (loaded from the lab's Parquet export) |
| View `sem.order_items_explore` | BigQuery view `sem.order_items_explore` (for SQL) and the LookML explore `order_items` (for Looker) |
| Superset dataset metrics | LookML measures (`lookml/views/order_items.view.lkml`) |
| `CREATE TABLE` in `looker_scratch` | PDTs (`lookml/views/derived_tables.view.lkml`), built by Looker in `looker_scratch` |
| Superset Jinja | LookML `parameter` + Liquid |
| Superset Row Level Security | `access_filter` + user attributes; `access_grant` for cost fields |
| Manual aggregate table | `aggregate_table` (aggregate awareness) |
| `run_tests.py` | LookML `test:` blocks (in `lookml/bw_lab.model.lkml`) |

## Setup

Requirements: a Google Cloud project with BigQuery, the gcloud SDK (or Cloud Shell), and a Looker (Google Cloud core) instance where you can create a project.

1. **Export** the lab data (from `lab/`, after `python build_lab.py`):
   `duckdb data/lab.duckdb -c ".read google/sql/00_export_to_parquet.sql"`. This writes 10 `data/bq_*.parquet` files.
2. **Load** them into BigQuery: `PROJECT=my-project LOCATION=EU bash google/sql/01_load_bigquery.sh`. This creates the datasets `thelook`, `bw_lab`, `sem` and `looker_scratch`, and the view `sem.order_items_explore`.
3. **Connect Looker**: Admin → Connections → BigQuery connection `bq_lab` to your project, with **PDTs enabled** and `looker_scratch` as the temp dataset (the service account needs BigQuery Data Editor on `looker_scratch` and Job User on the project).
4. **Create the LookML project** `bw_lab` (Develop → Projects → New, blank project), connect it to Git, and copy in `lookml/` (the model at the root, the views in `views/`). Validate, then commit.
5. **User attributes** (Exercise 9): Admin → User Attributes → `allowed_region` (default `%, NULL`, which means "all values") and `department` (default `sales`). Give yourself `department = finance` to see cost and margin.
6. SQL-only alternative: run `sql/bigquery_solutions.sql` section by section in the BigQuery console.

These files were written for this course and checked against the lab's schema. The export step is tested; the BigQuery SQL and LookML are untested on a live instance. Validate the project in the Looker IDE first.
