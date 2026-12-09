-- E07 · Non-cumulative key figure (stock on hand)
-- Roadmap: Phase 3 · Looker: snapshot table + measure filtered on period end
-- BW anchor: 0TOTALSTCK, non-cumulative with inflow/outflow, "last value" aggregation over time

-- 7a. Daily snapshot = running balance of movements per product (a PDT: build once, query many times)
CREATE OR REPLACE TABLE looker_scratch.stock_daily AS
WITH days AS (
    SELECT d::DATE AS snapshot_date
    FROM generate_series(TIMESTAMP '2023-01-01', TIMESTAMP '2025-12-31', INTERVAL 1 DAY) AS g(d)
), mv AS (
    SELECT product_id, movement_date, SUM(qty) AS qty
    FROM thelook.stock_movements
    GROUP BY ALL
), grid AS (
    SELECT p.product_id, d.snapshot_date FROM thelook.products p CROSS JOIN days d
)
SELECT g.product_id,
       g.snapshot_date,
       SUM(coalesce(mv.qty, 0)) OVER (PARTITION BY g.product_id ORDER BY g.snapshot_date) AS units_on_hand,
       g.snapshot_date = last_day(g.snapshot_date)                                         AS is_period_end
FROM grid g
LEFT JOIN mv ON mv.product_id = g.product_id AND mv.movement_date = g.snapshot_date;

-- 7b. WRONG: summing a stock over time (adds every day's balance)
SELECT date_trunc('month', snapshot_date)::DATE AS month, SUM(units_on_hand) AS stock_summed_WRONG
FROM looker_scratch.stock_daily
WHERE year(snapshot_date) = 2025
GROUP BY ALL ORDER BY month;

-- 7c. RIGHT: closing stock = balance on the last day of the period; average stock = mean of daily totals
WITH daily_total AS (
    SELECT snapshot_date, is_period_end, SUM(units_on_hand) AS total_units
    FROM looker_scratch.stock_daily
    GROUP BY ALL
)
SELECT date_trunc('month', snapshot_date)::DATE                     AS month,
       MAX(CASE WHEN is_period_end THEN total_units END)           AS closing_stock,
       round(AVG(total_units), 0)                                  AS average_daily_stock
FROM daily_total
WHERE year(snapshot_date) = 2025
GROUP BY ALL ORDER BY month;

-- 7d. Closing stock by category at year end 2025: summing across PRODUCTS is fine, across DAYS is not
SELECT p.category, SUM(s.units_on_hand) AS closing_stock_2025
FROM looker_scratch.stock_daily s
JOIN thelook.products p USING (product_id)
WHERE s.snapshot_date = DATE '2025-12-31'
GROUP BY ALL ORDER BY closing_stock_2025 DESC;
