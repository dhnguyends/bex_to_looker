-- E12 · Dashboard ("Looker Studio" emulation in Superset): supporting objects
-- The dashboard itself is built in the Superset UI (see LAB_WORKBOOK.md, Exercise 12).
-- Run E06 first (it creates bw_lab.org_hier_flat and sem.order_items_hier).

-- A small KPI view for the Big Number tiles (daily grain, booked orders only)
CREATE OR REPLACE VIEW sem.daily_kpis AS
SELECT created_date,
       SUM(net_value)                                          AS revenue,
       COUNT(DISTINCT order_id)                                AS orders,
       SUM(net_value) / NULLIF(COUNT(DISTINCT order_id), 0)    AS avg_order_value
FROM sem.order_items_explore
WHERE is_booked
GROUP BY ALL;

SELECT * FROM sem.daily_kpis ORDER BY created_date DESC LIMIT 7;
