-- E03 · Measures: basic, restricted (RKF) and calculated (CKF) key figures
-- Roadmap: Phase 2, week 5 · Looker: type: sum / filters: / type: number
-- Superset: define these as METRICS on the dataset sem.order_items_explore (SQL expression column below)

-- 3a. One query, every kind of key figure
SELECT category,
       SUM(net_value)                                                       AS revenue,              -- basic KF
       SUM(CASE WHEN status = 'Complete' THEN net_value END)                AS revenue_complete,     -- RKF
       SUM(CASE WHEN department = 'Women' THEN net_value END)               AS revenue_women,        -- RKF
       COUNT(DISTINCT order_id)                                             AS orders,
       SUM(net_value) / NULLIF(COUNT(DISTINCT order_id), 0)                 AS avg_order_value,      -- CKF
       (SUM(net_value) - SUM(cost_value)) / NULLIF(SUM(net_value), 0)       AS gross_margin_pct      -- CKF
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025
GROUP BY ALL
ORDER BY revenue DESC;

-- 3b. The classic error: average of ratios vs ratio of sums
SELECT round(AVG((net_value - cost_value) / net_value), 4)                   AS margin_avg_of_ratios_WRONG,
       round((SUM(net_value) - SUM(cost_value)) / SUM(net_value), 4)         AS margin_ratio_of_sums_RIGHT,
       round(AVG(net_value), 2)                                              AS avg_line_value,
       round(SUM(net_value) / COUNT(DISTINCT order_id), 2)                   AS avg_order_value
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025;

-- Superset metric definitions (Datasets -> sem.order_items_explore -> Edit -> Metrics -> + Add item)
--   revenue            SUM(net_value)
--   revenue_complete   SUM(CASE WHEN status = 'Complete' THEN net_value END)
--   orders             COUNT(DISTINCT order_id)
--   avg_order_value    SUM(net_value) / NULLIF(COUNT(DISTINCT order_id), 0)
--   gross_margin_pct   (SUM(net_value) - SUM(cost_value)) / NULLIF(SUM(net_value), 0)    d3 format: .1%
