-- E04 · Time: fiscal year and prior-year comparison
-- Roadmap: Phase 2 · Looker: dimension_group + fiscal_month_offset; measure type: period_over_period
-- BW anchor: 0FISCYEAR / 0FISCPER, offset variables "same period last year"

-- 4a. Revenue by fiscal year (April start, labelled by start year: FY2024 = Apr 2024 .. Mar 2025)
SELECT fiscal_year, SUM(net_value) AS revenue, COUNT(DISTINCT order_id) AS orders
FROM sem.order_items_explore
WHERE is_booked
GROUP BY ALL
ORDER BY fiscal_year;

-- 4b. Month vs same month last year: join on the date, never on "12 rows back"
WITH m AS (
    SELECT created_month, SUM(net_value) AS revenue
    FROM sem.order_items_explore
    WHERE is_booked
    GROUP BY ALL
)
SELECT cur.created_month,
       cur.revenue,
       py.revenue                                              AS revenue_prior_year,
       round(100 * (cur.revenue / py.revenue - 1), 1)          AS yoy_pct
FROM m cur
LEFT JOIN m py ON py.created_month = (cur.created_month - INTERVAL 1 YEAR)::DATE
WHERE cur.created_month >= DATE '2025-01-01'
ORDER BY cur.created_month;

-- 4c. Why not LAG(revenue, 12)? It silently compares the wrong months as soon as a month is missing.
--     At region level every month has sales, but at product level many months are empty:
WITH m AS (
    SELECT product_id, created_month, SUM(net_value) AS revenue
    FROM sem.order_items_explore
    WHERE is_booked
    GROUP BY ALL
), per_product AS (
    SELECT product_id, COUNT(*) AS months_with_sales FROM m GROUP BY ALL
)
SELECT COUNT(*)                                          AS products,
       COUNT(*) FILTER (WHERE months_with_sales < 36)    AS products_with_missing_months,
       MIN(months_with_sales)                            AS fewest_months_with_sales
FROM per_product;
--     For those products LAG(revenue, 12) points 13, 14 ... months back. The date join in 4b cannot drift.

-- Superset: Line chart -> Advanced analytics -> Time comparison "1 year ago", calculation "Percentage change"
