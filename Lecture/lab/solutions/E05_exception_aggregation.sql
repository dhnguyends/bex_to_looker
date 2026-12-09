-- E05 · Exception aggregation via a derived table (PDT)
-- Roadmap: Phase 3 · Looker: derived_table at the reference grain, then aggregate on top
-- BW anchor: key figure with exception aggregation "Average" over reference characteristics customer x month

-- 5a. Materialise the reference grain (customer x month) in the scratch schema = a PDT
CREATE OR REPLACE TABLE looker_scratch.customer_monthly AS
SELECT customer_id, created_month, SUM(net_value) AS monthly_revenue, COUNT(DISTINCT order_id) AS orders
FROM sem.order_items_explore
WHERE is_booked
GROUP BY ALL;

-- 5b. Average monthly revenue per active customer in 2025 (exception aggregation AVG)
SELECT round(AVG(monthly_revenue), 2)  AS avg_monthly_revenue_per_active_customer,
       COUNT(DISTINCT customer_id)     AS active_customers,
       COUNT(*)                        AS customer_months
FROM looker_scratch.customer_monthly
WHERE year(created_month) = 2025;

-- 5c. Two tempting but DIFFERENT numbers. Explain why each differs from 5b.
SELECT round(SUM(net_value) / COUNT(DISTINCT customer_id) / 12, 2) AS revenue_per_customer_per_calendar_month,
       round(AVG(net_value), 2)                                    AS avg_line_value
FROM sem.order_items_explore
WHERE is_booked AND created_year = 2025;

-- 5d. Exception aggregation "count": number of customers with more than 3 booked orders in 2025
SELECT COUNT(*) AS customers_with_more_than_3_orders
FROM (
    SELECT customer_id
    FROM sem.order_items_explore
    WHERE is_booked AND created_year = 2025
    GROUP BY customer_id
    HAVING COUNT(DISTINCT order_id) > 3
);
