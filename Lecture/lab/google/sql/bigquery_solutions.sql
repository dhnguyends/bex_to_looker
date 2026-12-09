-- BigQuery solutions for the 12 lab exercises (Google track).
-- Prerequisite: google/sql/00_export_to_parquet.sql, then 01_load_bigquery.sh (it creates sem.order_items_explore).
-- Set the default project in the console or bq; datasets: thelook, bw_lab, sem.
-- In Looker you rarely write this SQL: the Explore generates it (open the SQL tab). Reading it is the skill.

-- ===== E01
-- 1a. Revenue and orders by month, 2025, booked orders
SELECT created_month,
       SUM(net_value)           AS revenue,
       COUNT(DISTINCT order_id) AS orders
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY created_month
ORDER BY created_month;

-- 1b. Share of total by category (BEx "% of result")
SELECT category,
       SUM(net_value)                                               AS revenue,
       ROUND(100 * SUM(net_value) / SUM(SUM(net_value)) OVER (), 1) AS pct_of_total
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY category
ORDER BY revenue DESC;

-- 1c. Top 10 products with QUALIFY (BigQuery needs a WHERE, GROUP BY or HAVING next to QUALIFY: we have both)
SELECT product_name,
       category,
       SUM(net_value)                             AS revenue,
       RANK() OVER (ORDER BY SUM(net_value) DESC) AS rnk
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY product_name, category
QUALIFY rnk <= 10
ORDER BY rnk;

-- ===== E02
-- 2a. Truth: shipping at header grain
SELECT SUM(shipping_cost) AS shipping_truth
FROM thelook.orders
WHERE status NOT IN ('Cancelled', 'Returned');

-- 2b. The trap: join header to items, then sum the header field
SELECT SUM(o.shipping_cost) AS shipping_inflated
FROM thelook.orders o
JOIN thelook.order_items i ON i.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled', 'Returned');

-- 2c. Fix B by hand. Looker writes the same idea with a hash of the primary key
--     (FARM_FINGERPRINT on BigQuery): open the SQL tab of an Explore with orders.total_shipping.
SELECT (  SUM(DISTINCT o.order_id * 1000000000 + CAST(o.shipping_cost * 100 AS INT64))
        - SUM(DISTINCT o.order_id * 1000000000)) / 100 AS shipping_symmetric,
       SUM(i.net_value)                                 AS revenue_item_grain
FROM thelook.orders o
JOIN thelook.order_items i ON i.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled', 'Returned');

-- ===== E03
-- 3a. Every kind of key figure by category
SELECT category,
       SUM(net_value)                                                 AS revenue,
       SUM(IF(status = 'Complete', net_value, NULL))                  AS revenue_complete,
       SUM(IF(department = 'Women', net_value, NULL))                 AS revenue_women,
       COUNT(DISTINCT order_id)                                       AS orders,
       SAFE_DIVIDE(SUM(net_value), COUNT(DISTINCT order_id))          AS avg_order_value,
       SAFE_DIVIDE(SUM(net_value) - SUM(cost_value), SUM(net_value))  AS gross_margin_pct
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY category
ORDER BY revenue DESC;

-- 3b. Average of ratios (wrong) vs ratio of sums (right)
SELECT ROUND(AVG((net_value - cost_value) / net_value), 4)           AS margin_avg_of_ratios_wrong,
       ROUND((SUM(net_value) - SUM(cost_value)) / SUM(net_value), 4) AS margin_ratio_of_sums_right,
       ROUND(AVG(net_value), 2)                                      AS avg_line_value,
       ROUND(SUM(net_value) / COUNT(DISTINCT order_id), 2)           AS avg_order_value
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025;

-- ===== E04
-- 4a. Revenue by fiscal year (April start, labelled by start year)
SELECT fiscal_year, SUM(net_value) AS revenue, COUNT(DISTINCT order_id) AS orders
FROM sem.order_items_explore
WHERE is_booked
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- 4b. Month vs same month last year: join on the date
WITH m AS (
  SELECT created_month, SUM(net_value) AS revenue
  FROM sem.order_items_explore
  WHERE is_booked
  GROUP BY created_month
)
SELECT cur.created_month,
       cur.revenue,
       py.revenue                                     AS revenue_prior_year,
       ROUND(100 * (cur.revenue / py.revenue - 1), 1) AS yoy_pct
FROM m cur
LEFT JOIN m py ON py.created_month = DATE_SUB(cur.created_month, INTERVAL 1 YEAR)
WHERE cur.created_month >= DATE '2025-01-01'
ORDER BY cur.created_month;

-- 4c. Products with missing months (why LAG(revenue, 12) drifts)
WITH m AS (
  SELECT product_id, created_month
  FROM sem.order_items_explore
  WHERE is_booked
  GROUP BY product_id, created_month
), per_product AS (
  SELECT product_id, COUNT(*) AS months_with_sales FROM m GROUP BY product_id
)
SELECT COUNT(*)                        AS products,
       COUNTIF(months_with_sales < 36) AS products_with_missing_months,
       MIN(months_with_sales)          AS fewest_months_with_sales
FROM per_product;

-- ===== E05
-- 5a. The reference grain (customer x month): in Looker this is the customer_monthly PDT
WITH customer_monthly AS (
  SELECT customer_id, created_month, SUM(net_value) AS monthly_revenue
  FROM sem.order_items_explore
  WHERE is_booked
  GROUP BY customer_id, created_month
)
SELECT ROUND(AVG(monthly_revenue), 2) AS avg_monthly_revenue_per_active_customer,
       COUNT(DISTINCT customer_id)    AS active_customers,
       COUNT(*)                       AS customer_months
FROM customer_monthly
WHERE EXTRACT(YEAR FROM created_month) = 2025;

-- 5b. The two tempting but different numbers
SELECT ROUND(SUM(net_value) / COUNT(DISTINCT customer_id) / 12, 2) AS revenue_per_customer_per_calendar_month,
       ROUND(AVG(net_value), 2)                                    AS avg_line_value
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025;

-- 5c. Customers with more than 3 booked orders in 2025
SELECT COUNT(*) AS customers_with_more_than_3_orders
FROM (
  SELECT customer_id
  FROM sem.order_items_explore
  WHERE is_booked AND created_year = 2025
  GROUP BY customer_id
  HAVING COUNT(DISTINCT order_id) > 3
);

-- ===== E06
-- 6a. Flatten the hierarchy (the same SQL as the org_hier_flat PDT), then report with ROLLUP
WITH RECURSIVE h AS (
  SELECT node_id, node_name, 1 AS lvl, [node_name] AS path
  FROM bw_lab.org_hier WHERE parent_id IS NULL
  UNION ALL
  SELECT c.node_id, c.node_name, h.lvl + 1, ARRAY_CONCAT(h.path, [c.node_name])
  FROM bw_lab.org_hier c JOIN h ON c.parent_id = h.node_id
), flat AS (
  SELECT node_id AS leaf_id,
         COALESCE(path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_2,
         COALESCE(path[SAFE_OFFSET(2)], path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_3,
         COALESCE(path[SAFE_OFFSET(3)], path[SAFE_OFFSET(2)], path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_4
  FROM h
  WHERE node_id NOT IN (SELECT parent_id FROM bw_lab.org_hier WHERE parent_id IS NOT NULL)
)
SELECT COALESCE(f.level_2, '(Total)') AS region_node,
       COALESCE(f.level_3, '')        AS subregion_node,
       COALESCE(f.level_4, '')        AS country_node,
       SUM(e.net_value)               AS revenue_2025
FROM sem.order_items_explore e
JOIN flat f ON f.leaf_id = e.country_code
WHERE e.is_booked AND e.created_year = 2025
GROUP BY ROLLUP (f.level_2, f.level_3, f.level_4)
ORDER BY f.level_2 NULLS FIRST, f.level_3 NULLS FIRST, f.level_4 NULLS FIRST;

-- ===== E07
-- 7a. Closing and average daily stock per month in 2025 (the stock_daily PDT, inlined)
WITH days AS (
  SELECT d AS snapshot_date FROM UNNEST(GENERATE_DATE_ARRAY('2023-01-01', '2025-12-31')) AS d
), mv AS (
  SELECT product_id, movement_date, SUM(qty) AS qty FROM thelook.stock_movements GROUP BY 1, 2
), stock_daily AS (
  SELECT p.product_id, d.snapshot_date,
         SUM(COALESCE(mv.qty, 0)) OVER (PARTITION BY p.product_id ORDER BY d.snapshot_date) AS units_on_hand,
         d.snapshot_date = LAST_DAY(d.snapshot_date) AS is_period_end
  FROM thelook.products p CROSS JOIN days d
  LEFT JOIN mv ON mv.product_id = p.product_id AND mv.movement_date = d.snapshot_date
), daily_total AS (
  SELECT snapshot_date, is_period_end, SUM(units_on_hand) AS total_units
  FROM stock_daily GROUP BY 1, 2
)
SELECT DATE_TRUNC(snapshot_date, MONTH)                    AS month,
       SUM(total_units)                                   AS stock_summed_wrong,
       MAX(IF(is_period_end, total_units, NULL))          AS closing_stock,
       ROUND(AVG(total_units), 0)                         AS average_daily_stock
FROM daily_total
WHERE EXTRACT(YEAR FROM snapshot_date) = 2025
GROUP BY month
ORDER BY month;

-- ===== E08
-- 8a. Reconcile document currency back to USD at the daily rate (differences are cents of rounding)
SELECT e.doc_currency,
       ROUND(SUM(e.net_value_doc * fx.usd_per_unit), 2)                AS converted_usd,
       SUM(e.net_value)                                                 AS group_ccy_usd,
       ROUND(SUM(e.net_value_doc * fx.usd_per_unit) - SUM(e.net_value), 2) AS rounding_diff
FROM sem.order_items_explore e
JOIN bw_lab.fx_rates fx ON fx.currency = e.doc_currency AND fx.rate_date = e.created_date
GROUP BY e.doc_currency
ORDER BY group_ccy_usd DESC;

-- 8b. Revenue in each reporting currency (rounded per line, as in the lab)
SELECT fx.currency                                                        AS reporting_currency,
       SUM(CAST(ROUND(e.net_value / fx.usd_per_unit, 2) AS NUMERIC))      AS revenue_2025
FROM sem.order_items_explore e
JOIN bw_lab.fx_rates fx ON fx.rate_date = e.created_date
WHERE fx.currency IN ('USD', 'EUR', 'GBP', 'JPY')
  AND e.is_booked AND e.created_year = 2025
GROUP BY reporting_currency
ORDER BY reporting_currency;

-- 8c. BigQuery has its own parameters (query parameters), e.g. with the bq CLI:
--     bq query --use_legacy_sql=false --parameter=ccy::EUR \
--       'SELECT SUM(CAST(ROUND(e.net_value / fx.usd_per_unit, 2) AS NUMERIC)) FROM sem.order_items_explore e
--        JOIN bw_lab.fx_rates fx ON fx.rate_date = e.created_date AND fx.currency = @ccy
--        WHERE e.is_booked AND e.created_month = DATE "2025-01-01"'
--     In Looker the user-facing switch is the reporting_currency parameter (Liquid), not SQL.

-- ===== E09
-- 9a. What access_filter does, written by hand: one query, different rows per user attribute
SELECT ua.user_name, e.region, SUM(e.net_value) AS revenue_2025
FROM sem.order_items_explore e
JOIN bw_lab.user_attributes ua ON e.region LIKE ua.allowed_region
WHERE e.is_booked AND e.created_year = 2025
GROUP BY ua.user_name, e.region
ORDER BY ua.user_name, e.region;

-- 9b. BigQuery can also secure rows itself (row access policies on TABLES, per Google identity).
--     With Looker's single service-account connection, Looker's access_filter is the usual choice.
-- CREATE ROW ACCESS POLICY emea_only ON thelook.countries
--   GRANT TO ('user:anna@example.com') FILTER USING (region = 'EMEA');

-- ===== E10
-- 10a. A partitioned and clustered copy of the explore (~ BW aggregate / BWA)
CREATE OR REPLACE TABLE sem.order_items_part
PARTITION BY created_date
CLUSTER BY region, category AS
SELECT * FROM sem.order_items_explore;

-- 10b. Compare the bytes each query would scan (dry run, nothing is billed):
--   bq query --dry_run --use_legacy_sql=false 'SELECT SUM(net_value) FROM sem.order_items_part WHERE created_date >= "2025-01-01"'
--   bq query --dry_run --use_legacy_sql=false 'SELECT SUM(net_value) FROM sem.order_items_part WHERE created_year = 2025'
-- The first filters the partition column and prunes; the second reads every partition.

-- 10c. Rollup and base table must agree
SELECT (SELECT SUM(revenue) FROM (
          SELECT created_month, category, region, SUM(net_value) AS revenue
          FROM sem.order_items_explore WHERE is_booked GROUP BY 1, 2, 3)
        WHERE EXTRACT(YEAR FROM created_month) = 2025)                                           AS from_rollup,
       (SELECT SUM(net_value) FROM sem.order_items_explore WHERE is_booked AND created_year = 2025) AS from_base;

-- 10d. Distinct counts do not roll up
SELECT (SELECT SUM(n) FROM (SELECT created_month, category, COUNT(DISTINCT order_id) AS n
                            FROM sem.order_items_explore WHERE is_booked AND created_year = 2025
                            GROUP BY created_month, category))                     AS summed_monthly_category_distincts,
       (SELECT COUNT(DISTINCT order_id) FROM sem.order_items_explore
        WHERE is_booked AND created_year = 2025)                                   AS true_distinct_orders;

-- ===== E11
-- 11a. The reconciliation, on the BW posting date (CET = UTC+1 in the lab)
WITH bw AS (
  SELECT e.*, DATE(TIMESTAMP_ADD(e.created_at, INTERVAL 1 HOUR)) AS posting_date_cet
  FROM sem.order_items_explore e
  WHERE e.is_booked
), looker AS (
  SELECT 'FY2024 net revenue (Apr 2024 - Mar 2025)' AS test_cut, CAST(NULL AS STRING) AS region, SUM(net_value) AS actual
  FROM bw WHERE posting_date_cet BETWEEN '2024-04-01' AND '2025-03-31'
  UNION ALL
  SELECT 'Jan 2025 net revenue by region', region, SUM(net_value)
  FROM bw WHERE posting_date_cet BETWEEN '2025-01-01' AND '2025-01-31'
  GROUP BY region
  UNION ALL
  SELECT 'Distinct orders 2025', NULL, COUNT(DISTINCT order_id)
  FROM bw WHERE EXTRACT(YEAR FROM posting_date_cet) = 2025
)
SELECT r.test_cut, r.region, r.bex_value AS expected, l.actual,
       IF(ABS(r.bex_value - l.actual) < 0.01, 'PASS', 'FAIL') AS result
FROM bw_lab.bex_reference r
LEFT JOIN looker l ON l.test_cut = r.test_cut AND IFNULL(l.region, '') = IFNULL(r.region, '')
ORDER BY r.test_cut, r.region;

-- ===== E12
-- 12a. The daily KPI rows behind the single-value tiles (in Looker, the tiles query the Explore directly)
SELECT created_date,
       SUM(net_value)                                        AS revenue,
       COUNT(DISTINCT order_id)                              AS orders,
       SAFE_DIVIDE(SUM(net_value), COUNT(DISTINCT order_id)) AS avg_order_value
FROM sem.order_items_explore
WHERE is_booked
GROUP BY created_date
ORDER BY created_date DESC
LIMIT 7;
