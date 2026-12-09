-- E10 · Performance: partition pruning and aggregate tables
-- Roadmap: Phase 5 · Looker: PDTs, aggregate_table (aggregate awareness) · BigQuery: partitioning/clustering
-- BW anchor: aggregates / BWA / HANA in-memory. Run from the lab/ folder (relative paths).

-- 10a. Partitioned Parquet = a BigQuery table partitioned by year
COPY (SELECT *, created_year AS yr FROM sem.order_items_explore)
TO 'data/order_items_parquet' (FORMAT parquet, PARTITION_BY (yr), OVERWRITE_OR_IGNORE);

-- 10b. Partition pruning: only the yr=2025 folder is read. Compare "Files Read" in the two plans.
--      Ignore the timings: on 60k rows they are noise (cold cache). In BigQuery the bill follows
--      bytes scanned, so count what is read, not milliseconds.
EXPLAIN ANALYZE
SELECT SUM(net_value) FROM read_parquet('data/order_items_parquet/*/*.parquet', hive_partitioning = true)
WHERE yr = 2025;

EXPLAIN ANALYZE
SELECT SUM(net_value) FROM read_parquet('data/order_items_parquet/*/*.parquet', hive_partitioning = true)
WHERE created_date >= DATE '2025-01-01';   -- filter on a non-partition column: every file is opened

-- 10c. Aggregate table (= Looker aggregate_table / BW aggregate). Grain: month x category x region.
CREATE OR REPLACE TABLE looker_scratch.agg_month_category_region AS
SELECT created_month, category, region,
       SUM(net_value) AS revenue,
       COUNT(*)       AS item_count
FROM sem.order_items_explore
WHERE is_booked
GROUP BY ALL;

-- 10d. Same answer from the rollup and from the base table? (aggregate awareness must be invisible to users)
SELECT (SELECT SUM(revenue) FROM looker_scratch.agg_month_category_region WHERE year(created_month) = 2025) AS from_rollup,
       (SELECT SUM(net_value) FROM sem.order_items_explore WHERE is_booked AND created_year = 2025)       AS from_base;

-- 10e. Why can't the rollup answer "distinct orders per quarter"? Show the double count.
SELECT (SELECT SUM(n) FROM (SELECT created_month, COUNT(DISTINCT order_id) AS n
                            FROM sem.order_items_explore WHERE is_booked AND created_year = 2025
                            GROUP BY created_month, category))                      AS summed_monthly_category_distincts,
       (SELECT COUNT(DISTINCT order_id) FROM sem.order_items_explore
        WHERE is_booked AND created_year = 2025)                                    AS true_distinct_orders;
