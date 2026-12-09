-- =====================================================================================
-- BEx -> LookML lab database (DuckDB)
-- Emulates the BigQuery setup of the roadmap:
--   schema thelook        ~ bigquery-public-data.thelook_ecommerce (source "InfoProviders")
--   schema bw_lab         ~ your BW-style helper tables (FX rates, hierarchy, BEx reference results)
--   schema looker_scratch ~ the scratch dataset where Looker writes PDTs
--   schema sem            ~ the semantic layer (views that play the role of LookML explores)
--
-- Run:  duckdb data/lab.duckdb -c ".read sql/00_build_lab.sql"   (DuckDB CLI; create the data/ folder first)
--   or: python build_lab.py                                  (Python + duckdb package)
--
-- Deterministic: no random(); a small integer hash generates the data, so every learner
-- (and the Superset container) gets exactly the same rows and the same answers.
-- =====================================================================================

CREATE SCHEMA IF NOT EXISTS thelook;
CREATE SCHEMA IF NOT EXISTS bw_lab;
CREATE SCHEMA IF NOT EXISTS looker_scratch;
CREATE SCHEMA IF NOT EXISTS sem;

-- Pseudo-random number in [0,1) from an id and a salt: first 32 bits of an MD5 hash.
-- MD5 is a fixed standard, so the data is identical on every DuckDB version and machine.
CREATE OR REPLACE MACRO prand(i, salt) AS
    ('0x' || left(md5(CAST(i AS VARCHAR) || '-' || CAST(salt AS VARCHAR)), 8))::BIGINT / 4294967296.0;

-- -------------------------------------------------------------------------------------
-- Master data: countries (with sales-org leaf, region and document currency)
-- -------------------------------------------------------------------------------------
CREATE OR REPLACE TABLE thelook.countries AS
SELECT * FROM (VALUES
    ('US', 'United States',  'AMER', 'USD'),
    ('CA', 'Canada',         'AMER', 'CAD'),
    ('BR', 'Brazil',         'AMER', 'BRL'),
    ('DE', 'Germany',        'EMEA', 'EUR'),
    ('FR', 'France',         'EMEA', 'EUR'),
    ('ES', 'Spain',          'EMEA', 'EUR'),
    ('UK', 'United Kingdom', 'EMEA', 'GBP'),
    ('JP', 'Japan',          'APAC', 'JPY'),
    ('AU', 'Australia',      'APAC', 'AUD'),
    ('IN', 'India',          'APAC', 'INR')
) AS t(country_code, country, region, currency);

-- Customers (~ 0CUSTOMER master data)
CREATE OR REPLACE TABLE thelook.customers AS
SELECT
    i                                                        AS customer_id,
    'Customer ' || lpad(i::VARCHAR, 4, '0')                  AS customer_name,
    (['US','US','US','US','DE','DE','UK','UK','FR','ES','CA','BR','JP','AU','IN'])
        [1 + floor(prand(i, 1) * 15)::INT]                   AS country_code,
    (['Search','Search','Organic','Email','Display','Facebook'])
        [1 + floor(prand(i, 2) * 6)::INT]                    AS traffic_source,
    DATE '2022-01-01' + floor(prand(i, 3) * 1300)::INT       AS signup_date
FROM range(1, 3001) AS r(i);

-- Products (~ 0MATERIAL master data, department > category > brand > product)
CREATE OR REPLACE TABLE thelook.products AS
WITH base AS (
    SELECT
        i AS product_id,
        (['Outerwear','Jeans','Sweaters','Shoes','Accessories','Active','Swim','Sleepwear'])
            [1 + (i % 8)]                                     AS category,
        (['Northpeak','Rivet','Alder','Kinto','Solace','Marlow'])
            [1 + floor(prand(i, 4) * 6)::INT]                 AS brand,
        CASE WHEN prand(i, 17) < 0.55 THEN 'Women' ELSE 'Men' END AS department,
        CAST(round(5 + prand(i, 5) * 95, 2) AS DECIMAL(10,2)) AS cost
    FROM range(1, 241) AS r(i)
)
SELECT product_id,
       category || ' ' || brand || ' #' || lpad(product_id::VARCHAR, 3, '0') AS product_name,
       brand, category, department, cost,
       CAST(round(cost * (1.35 + prand(product_id, 6) * 1.15), 2) AS DECIMAL(10,2)) AS retail_price
FROM base;

-- -------------------------------------------------------------------------------------
-- Transaction data
-- -------------------------------------------------------------------------------------
-- Order header (~ sales document header). shipping_cost lives at HEADER grain: the fanout trap.
CREATE OR REPLACE TABLE thelook.orders AS
SELECT
    i                                                                      AS order_id,
    1 + floor(prand(i, 7) * 3000)::INT                                     AS customer_id,
    -- growth over time: sqrt skews orders towards later dates; created_at is stored in UTC
    TIMESTAMP '2023-01-01 00:00:00'
        + to_days(floor(1095 * sqrt(prand(i, 8)))::INT)
        + to_minutes(floor(prand(i, 9) * 1440)::INT)                       AS created_at,
    CASE
        WHEN prand(i, 10) < 0.70 THEN 'Complete'
        WHEN prand(i, 10) < 0.82 THEN 'Shipped'
        WHEN prand(i, 10) < 0.90 THEN 'Processing'
        WHEN prand(i, 10) < 0.96 THEN 'Cancelled'
        ELSE 'Returned'
    END                                                                    AS status,
    CAST(round(4.95 + prand(i, 11) * 10, 2) AS DECIMAL(10,2))              AS shipping_cost
FROM range(1, 25001) AS r(i);

-- FX rates (~ TCURR): USD value of one unit of currency, daily
CREATE OR REPLACE TABLE bw_lab.fx_rates AS
WITH ccy AS (
    SELECT * FROM (VALUES ('USD', 1.0, 0), ('EUR', 1.08, 1), ('GBP', 1.27, 2), ('CAD', 0.74, 3),
                          ('BRL', 0.19, 4), ('JPY', 0.0068, 5), ('AUD', 0.66, 6), ('INR', 0.012, 7))
           AS t(currency, base_rate, k)
)
SELECT d::DATE AS rate_date,
       currency,
       CASE WHEN currency = 'USD' THEN 1.0
            ELSE round(base_rate * (1 + 0.04 * sin(datediff('day', DATE '2023-01-01', d::DATE) / 45.0 + k)), 6)
       END AS usd_per_unit
FROM generate_series(TIMESTAMP '2023-01-01', TIMESTAMP '2025-12-31', INTERVAL 1 DAY) AS g(d)
CROSS JOIN ccy;

-- Order items (~ sales document items / ADSO). net_value in group currency (USD) AND document currency.
CREATE OR REPLACE TABLE thelook.order_items AS
WITH lines AS (
    SELECT o.order_id, o.created_at, o.status, o.customer_id,
           unnest(range(1, 2 + floor(prand(o.order_id, 12) * 4)::INT)) AS line_no
    FROM thelook.orders o
), priced AS (
    SELECT l.*,
           l.order_id * 10 + l.line_no                                        AS item_id,
           1 + floor(prand(l.order_id * 10 + l.line_no, 13) * 240)::INT       AS product_id,
           1 + floor(prand(l.order_id * 10 + l.line_no, 14) * 3)::INT         AS quantity,
           ([0.0, 0.0, 0.1, 0.2])[1 + floor(prand(l.order_id * 10 + l.line_no, 15) * 4)::INT] AS discount
    FROM lines l
)
SELECT p.item_id, p.order_id, p.line_no, p.product_id, p.quantity,
       CAST(round(p.quantity * pr.retail_price * (1 - p.discount), 2) AS DECIMAL(12,2)) AS net_value,      -- USD
       CAST(round(p.quantity * pr.cost, 2) AS DECIMAL(12,2))   AS cost_value,     -- USD
       c.currency                                                             AS doc_currency,
       CAST(round(round(p.quantity * pr.retail_price * (1 - p.discount), 2) / fx.usd_per_unit, 2) AS DECIMAL(14,2)) AS net_value_doc
FROM priced p
JOIN thelook.products  pr ON pr.product_id = p.product_id
JOIN thelook.customers cu ON cu.customer_id = p.customer_id
JOIN thelook.countries c  ON c.country_code = cu.country_code
JOIN bw_lab.fx_rates   fx ON fx.currency = c.currency AND fx.rate_date = p.created_at::DATE;

-- Stock movements (~ 2LIS_03_BF material movements): receipts every 28 days, issues from shipped/complete sales
CREATE OR REPLACE TABLE thelook.stock_movements AS
SELECT product_id, movement_date, 'OPENING' AS movement_type, 150 AS qty
FROM (SELECT product_id, DATE '2023-01-01' AS movement_date FROM thelook.products)
UNION ALL
SELECT p.product_id, (DATE '2023-01-01' + to_days(n * 28))::DATE, 'RECEIPT',
       5 + floor(prand(p.product_id * 100 + n, 16) * 21)::INT
FROM thelook.products p, range(1, 40) AS r(n)
UNION ALL
SELECT i.product_id, o.created_at::DATE, 'ISSUE', -SUM(i.quantity)::INT
FROM thelook.order_items i JOIN thelook.orders o USING (order_id)
WHERE o.status IN ('Complete', 'Shipped')
GROUP BY ALL;

-- -------------------------------------------------------------------------------------
-- BW-style helper tables
-- -------------------------------------------------------------------------------------
-- Unbalanced sales-organisation hierarchy (~ parent-child hierarchy on 0SALESORG / country)
CREATE OR REPLACE TABLE bw_lab.org_hier AS
SELECT * FROM (VALUES
    ('GLOBAL', NULL,      'Global Sales'),
    ('EMEA',   'GLOBAL',  'EMEA'),
    ('AMER',   'GLOBAL',  'Americas'),
    ('APAC',   'GLOBAL',  'Asia-Pacific'),
    ('DACH',   'EMEA',    'DACH'),
    ('WEU',    'EMEA',    'Western Europe'),
    ('NAM',    'AMER',    'North America'),
    ('DE',     'DACH',    'Germany'),
    ('FR',     'WEU',     'France'),
    ('ES',     'WEU',     'Spain'),
    ('UK',     'EMEA',    'United Kingdom'),   -- leaf at level 3 (unbalanced)
    ('US',     'NAM',     'United States'),
    ('CA',     'NAM',     'Canada'),
    ('BR',     'AMER',    'Brazil'),           -- leaf at level 3
    ('JP',     'APAC',    'Japan'),
    ('AU',     'APAC',    'Australia'),
    ('IN',     'APAC',    'India')
) AS t(node_id, parent_id, node_name);

-- "User attributes" (~ Looker Admin -> User Attributes; BW analysis authorizations). '%' = all regions.
CREATE OR REPLACE TABLE bw_lab.user_attributes AS
SELECT * FROM (VALUES
    ('anna',  'EMEA', 'sales'),
    ('bruno', 'AMER', 'sales'),
    ('chen',  'APAC', 'finance'),
    ('admin', '%',    'finance')
) AS t(user_name, allowed_region, department);

-- "BEx query results" captured from the legacy BW system, used for reconciliation (Exercise 11).
-- BW stored the posting date in CET (UTC+1, DST ignored for the lab) and excluded Cancelled and Returned.
CREATE OR REPLACE TABLE bw_lab.bex_reference AS
WITH bw AS (
    SELECT o.order_id, o.status, (o.created_at + INTERVAL 1 HOUR)::DATE AS posting_date,
           c.region, i.net_value
    FROM thelook.order_items i
    JOIN thelook.orders o    USING (order_id)
    JOIN thelook.customers cu USING (customer_id)
    JOIN thelook.countries c  USING (country_code)
    WHERE o.status NOT IN ('Cancelled', 'Returned')
)
SELECT 'FY2024 net revenue (Apr 2024 - Mar 2025)' AS test_cut, NULL::VARCHAR AS region,
       CAST(SUM(net_value) AS DECIMAL(14,2)) AS bex_value
FROM bw WHERE posting_date BETWEEN DATE '2024-04-01' AND DATE '2025-03-31'
UNION ALL
SELECT 'Jan 2025 net revenue by region', region, CAST(SUM(net_value) AS DECIMAL(14,2))
FROM bw WHERE posting_date BETWEEN DATE '2025-01-01' AND DATE '2025-01-31'
GROUP BY region
UNION ALL
SELECT 'Distinct orders 2025', NULL, CAST(COUNT(DISTINCT order_id) AS DECIMAL(14,2))
FROM bw WHERE year(posting_date) = 2025;

-- -------------------------------------------------------------------------------------
-- Semantic layer starter: the "explore" view (one row per order item, master data joined many_to_one)
-- Superset dataset sem.order_items_explore plays the role of the LookML explore order_items.
-- -------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW sem.order_items_explore AS
SELECT
    i.item_id, i.order_id, i.line_no,
    o.created_at,
    o.created_at::DATE                                   AS created_date,
    date_trunc('month', o.created_at)::DATE              AS created_month,
    year(o.created_at)                                   AS created_year,
    -- fiscal year starting in April, labelled by its START year (SAP convention): FY2024 = Apr 2024 .. Mar 2025
    -- (tools label fiscal years differently: always check which year your BI tool prints)
    year(o.created_at - INTERVAL 3 MONTH)                AS fiscal_year,
    o.status,
    o.status NOT IN ('Cancelled', 'Returned')            AS is_booked,      -- yesno dimension (~ BEx fixed restriction)
    cu.customer_id, cu.customer_name, cu.traffic_source,
    c.country_code, c.country, c.region,
    p.product_id, p.product_name, p.brand, p.category, p.department,
    i.quantity, i.net_value, i.cost_value, i.doc_currency, i.net_value_doc
FROM thelook.order_items i
JOIN thelook.orders    o  ON o.order_id     = i.order_id
JOIN thelook.customers cu ON cu.customer_id = o.customer_id
JOIN thelook.countries c  ON c.country_code = cu.country_code
JOIN thelook.products  p  ON p.product_id   = i.product_id;

-- Row counts for a quick sanity check
SELECT 'customers' AS tbl, COUNT(*) AS n FROM thelook.customers
UNION ALL SELECT 'products', COUNT(*) FROM thelook.products
UNION ALL SELECT 'orders', COUNT(*) FROM thelook.orders
UNION ALL SELECT 'order_items', COUNT(*) FROM thelook.order_items
UNION ALL SELECT 'stock_movements', COUNT(*) FROM thelook.stock_movements
UNION ALL SELECT 'fx_rates', COUNT(*) FROM bw_lab.fx_rates;
