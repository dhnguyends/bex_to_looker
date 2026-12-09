-- E01 · Warm-up: a BEx query written as SQL (BigQuery dialect habits, run in DuckDB)
-- Roadmap: Phase 0 · Looker: the SQL tab of every Explore · BW: what the OLAP engine generates for you

-- 1a. Revenue and orders by month, 2025, booked orders only (rows = 0CALMONTH, key figures = revenue, orders)
SELECT created_month,
       SUM(net_value)           AS revenue,
       COUNT(DISTINCT order_id) AS orders
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY ALL
ORDER BY created_month;

-- 1b. Share of total by category: a window function over an aggregate (BEx: "% of result")
SELECT category,
       SUM(net_value)                                               AS revenue,
       round(100 * SUM(net_value) / SUM(SUM(net_value)) OVER (), 1) AS pct_of_total
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY ALL
ORDER BY revenue DESC;

-- 1c. Top 10 products (BEx condition "Top 10") with QUALIFY (also valid in BigQuery)
SELECT product_name,
       category,
       SUM(net_value)                             AS revenue,
       RANK() OVER (ORDER BY SUM(net_value) DESC) AS rnk
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY product_name, category          -- explicit: DuckDB does not combine QUALIFY with GROUP BY ALL
QUALIFY rnk <= 10
ORDER BY rnk;
