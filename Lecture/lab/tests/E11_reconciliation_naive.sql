-- E11 · Reconciliation as a regression test (first attempt: some cuts FAIL on purpose)
-- Roadmap: Phase 3, step 3 · Looker: test: blocks with explore_source + assert
-- Run:  python run_tests.py tests/E11_reconciliation_naive.sql
-- Contract: return columns test_cut, region, expected, actual. A row passes when |expected - actual| <= 0.01.
WITH looker AS (
    SELECT 'FY2024 net revenue (Apr 2024 - Mar 2025)' AS test_cut, NULL::VARCHAR AS region,
           SUM(net_value)::DECIMAL(14,2) AS actual
    FROM sem.order_items_explore
    WHERE is_booked AND created_date BETWEEN DATE '2024-04-01' AND DATE '2025-03-31'
    UNION ALL
    SELECT 'Jan 2025 net revenue by region', region, SUM(net_value)::DECIMAL(14,2)
    FROM sem.order_items_explore
    WHERE is_booked AND created_date BETWEEN DATE '2025-01-01' AND DATE '2025-01-31'
    GROUP BY region
    UNION ALL
    SELECT 'Distinct orders 2025', NULL, COUNT(DISTINCT order_id)::DECIMAL(14,2)
    FROM sem.order_items_explore
    WHERE is_booked AND created_year = 2025
)
SELECT r.test_cut, r.region, r.bex_value AS expected, l.actual
FROM bw_lab.bex_reference r
LEFT JOIN looker l ON l.test_cut = r.test_cut AND l.region IS NOT DISTINCT FROM r.region
ORDER BY r.test_cut, r.region;
