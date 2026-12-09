-- Google track, step 0 (DuckDB): export the lab tables to Parquet so BigQuery holds the SAME data.
-- Run from the lab/ folder after `python build_lab.py`:
--     duckdb data/lab.duckdb -c ".read google/sql/00_export_to_parquet.sql"
-- created_at is stored in UTC. It is written as a UTC-adjusted timestamp so that BigQuery loads it as TIMESTAMP.

SET TimeZone = 'UTC';

COPY thelook.countries  TO 'data/bq_countries.parquet'  (FORMAT parquet);
COPY thelook.customers  TO 'data/bq_customers.parquet'  (FORMAT parquet);
COPY thelook.products   TO 'data/bq_products.parquet'   (FORMAT parquet);
COPY (SELECT * REPLACE (created_at::TIMESTAMPTZ AS created_at) FROM thelook.orders)
                        TO 'data/bq_orders.parquet'     (FORMAT parquet);
COPY thelook.order_items     TO 'data/bq_order_items.parquet'     (FORMAT parquet);
COPY thelook.stock_movements TO 'data/bq_stock_movements.parquet' (FORMAT parquet);

COPY bw_lab.fx_rates        TO 'data/bq_fx_rates.parquet'        (FORMAT parquet);
COPY bw_lab.org_hier        TO 'data/bq_org_hier.parquet'        (FORMAT parquet);
COPY bw_lab.user_attributes TO 'data/bq_user_attributes.parquet' (FORMAT parquet);
COPY bw_lab.bex_reference   TO 'data/bq_bex_reference.parquet'   (FORMAT parquet);
