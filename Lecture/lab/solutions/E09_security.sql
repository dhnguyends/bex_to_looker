-- E09 · Row- and column-level security
-- Roadmap: Phase 5 · Looker: user attributes + access_filter (rows), access_grant (columns)
-- BW anchor: analysis authorizations (RSECADMIN) on 0SALESORG / region; hiding cost key figures

-- 9a. "User attributes" table (in Looker these live in Admin -> User Attributes). Created by 00_build_lab.sql.
SELECT * FROM bw_lab.user_attributes ORDER BY user_name;     -- '%' = all regions

-- 9b. access_filter emulation: the same query returns different rows per user
SELECT ua.user_name, e.region, SUM(e.net_value) AS revenue_2025
FROM sem.order_items_explore e
JOIN bw_lab.user_attributes ua ON e.region LIKE ua.allowed_region
WHERE e.is_booked AND e.created_year = 2025
GROUP BY ALL ORDER BY ua.user_name, e.region;

-- 9c. access_grant emulation: a column-restricted dataset for users without the "finance" department
CREATE OR REPLACE VIEW sem.order_items_explore_sales AS
SELECT * EXCLUDE (cost_value)
FROM sem.order_items_explore;

-- Superset (UI):
--   1. Settings -> List Roles: create role "Sales_EMEA" (copy Gamma permissions + datasource access on
--      sem.order_items_explore_sales).
--   2. Settings -> Row Level Security -> + : Filter type Regular, Tables: order_items_explore_sales,
--      Roles: Sales_EMEA, Group key: region, Clause:  region = 'EMEA'
--   3. Settings -> List Users: create user anna with role Sales_EMEA; log in as anna and open any chart.
--   4. Advanced: one rule for everyone, driven by the attribute table (Jinja in the RLS clause):
--        EXISTS (SELECT 1 FROM bw_lab.user_attributes ua
--                WHERE ua.user_name = '{{ current_username() }}' AND region LIKE ua.allowed_region)
