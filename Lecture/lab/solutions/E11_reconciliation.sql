-- E11 · Reconciliation, fixed IN THE MODEL (not in each query)
-- Root cause: BW posted on the CET calendar date; the lake stores created_at in UTC.
-- Orders created between 23:00 and 24:00 UTC belong to the NEXT day in BW.
-- Fix: expose the BW posting date as a dimension of the semantic layer, then test against it.
-- Run:  python run_tests.py solutions/E11_reconciliation.sql      (all rows PASS)

CREATE OR REPLACE VIEW sem.order_items_explore_bw AS
SELECT *,
       (created_at + INTERVAL 1 HOUR)::DATE              AS posting_date_cet,   -- CET, DST ignored in the lab
       year((created_at + INTERVAL 1 HOUR)::DATE)        AS posting_year_cet
FROM sem.order_items_explore;

WITH looker AS (
    SELECT 'FY2024 net revenue (Apr 2024 - Mar 2025)' AS test_cut, NULL::VARCHAR AS region,
           SUM(net_value)::DECIMAL(14,2) AS actual
    FROM sem.order_items_explore_bw
    WHERE is_booked AND posting_date_cet BETWEEN DATE '2024-04-01' AND DATE '2025-03-31'
    UNION ALL
    SELECT 'Jan 2025 net revenue by region', region, SUM(net_value)::DECIMAL(14,2)
    FROM sem.order_items_explore_bw
    WHERE is_booked AND posting_date_cet BETWEEN DATE '2025-01-01' AND DATE '2025-01-31'
    GROUP BY region
    UNION ALL
    SELECT 'Distinct orders 2025', NULL, COUNT(DISTINCT order_id)::DECIMAL(14,2)
    FROM sem.order_items_explore_bw
    WHERE is_booked AND posting_year_cet = 2025
)
SELECT r.test_cut, r.region, r.bex_value AS expected, l.actual
FROM bw_lab.bex_reference r
LEFT JOIN looker l ON l.test_cut = r.test_cut AND l.region IS NOT DISTINCT FROM r.region
ORDER BY r.test_cut, r.region;
