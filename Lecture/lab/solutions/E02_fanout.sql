-- E02 · Fanout and symmetric aggregates (the in-class exercise)
-- Roadmap: Phase 2, week 4 · Looker: primary_key + relationship -> symmetric aggregates
-- BW anchor: a CompositeProvider join that duplicates header key figures

-- 2a. Ground truth: shipping cost lives on the order HEADER (one row per order)
SELECT SUM(shipping_cost) AS shipping_truth
FROM thelook.orders
WHERE status NOT IN ('Cancelled', 'Returned');

-- 2b. The trap: join header -> items (one_to_many), then SUM the header field
SELECT SUM(o.shipping_cost) AS shipping_inflated
FROM thelook.orders o
JOIN thelook.order_items i ON i.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled', 'Returned');

-- 2c. How much inflation? (= average number of items per order)
SELECT round(
         (SELECT SUM(o.shipping_cost) FROM thelook.orders o JOIN thelook.order_items i USING (order_id)
          WHERE o.status NOT IN ('Cancelled', 'Returned'))
       / (SELECT SUM(shipping_cost) FROM thelook.orders WHERE status NOT IN ('Cancelled', 'Returned')), 3)
       AS inflation_factor;

-- 2d. Fix A: aggregate each fact at its own grain, then combine (what a derived table / PDT does)
WITH hdr AS (
    SELECT SUM(shipping_cost) AS shipping FROM thelook.orders WHERE status NOT IN ('Cancelled', 'Returned')
), itm AS (
    SELECT SUM(i.net_value) AS revenue
    FROM thelook.order_items i JOIN thelook.orders o USING (order_id)
    WHERE o.status NOT IN ('Cancelled', 'Returned')
)
SELECT revenue, shipping, round(100 * shipping / revenue, 2) AS shipping_pct_of_revenue
FROM hdr, itm;

-- 2e. Fix B: Looker's "symmetric aggregate" trick, by hand.
--     Make each header value unique by adding a huge multiple of its primary key, SUM DISTINCT,
--     then subtract the SUM DISTINCT of the keys alone. Duplicated rows collapse; distinct orders survive.
--     (Looker generates this SQL automatically, using a hash of the primary_key, when relationship
--      is one_to_many/many_to_one and every view has a primary_key.)
SELECT (  SUM(DISTINCT o.order_id::HUGEINT * 1000000000 + CAST(o.shipping_cost * 100 AS HUGEINT))
        - SUM(DISTINCT o.order_id::HUGEINT * 1000000000)) / 100.0 AS shipping_symmetric,
       SUM(i.net_value)                                            AS revenue_item_grain
FROM thelook.orders o
JOIN thelook.order_items i ON i.order_id = o.order_id
WHERE o.status NOT IN ('Cancelled', 'Returned');
