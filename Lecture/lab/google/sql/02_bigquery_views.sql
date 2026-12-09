-- Google track, step 2 (BigQuery): the same denormalised "explore" view as the DuckDB lab.
-- Useful for the BigQuery SQL solutions. In Looker you do NOT need it: the LookML explore
-- (google/lookml) joins the base tables itself, which is the point of a semantic layer.
CREATE OR REPLACE VIEW sem.order_items_explore AS
SELECT
  i.item_id, i.order_id, i.line_no,
  o.created_at,
  DATE(o.created_at)                                        AS created_date,
  DATE_TRUNC(DATE(o.created_at), MONTH)                     AS created_month,
  EXTRACT(YEAR FROM o.created_at)                           AS created_year,
  -- fiscal year starting in April, labelled by its START year: FY2024 = Apr 2024 .. Mar 2025
  EXTRACT(YEAR FROM DATE_SUB(DATE(o.created_at), INTERVAL 3 MONTH)) AS fiscal_year,
  o.status,
  o.status NOT IN ('Cancelled', 'Returned')                 AS is_booked,
  cu.customer_id, cu.customer_name, cu.traffic_source,
  c.country_code, c.country, c.region,
  p.product_id, p.product_name, p.brand, p.category, p.department,
  i.quantity, i.net_value, i.cost_value, i.doc_currency, i.net_value_doc
FROM thelook.order_items i
JOIN thelook.orders    o  ON o.order_id     = i.order_id
JOIN thelook.customers cu ON cu.customer_id = o.customer_id
JOIN thelook.countries c  ON c.country_code = cu.country_code
JOIN thelook.products  p  ON p.product_id   = i.product_id;
