-- E08 · Currency translation and parameters
-- Roadmap: Phase 3 · Looker: FX join + parameter / Liquid · BW anchor: currency translation type (RSCUR), formula variable

-- 8a. Reconcile document currency back to group currency (USD) at the daily rate
SELECT e.doc_currency,
       SUM(e.net_value_doc)                                       AS amount_doc_ccy,
       round(SUM(e.net_value_doc * fx.usd_per_unit), 2)           AS converted_usd,
       SUM(e.net_value)                                           AS group_ccy_usd,
       round(SUM(e.net_value_doc * fx.usd_per_unit) - SUM(e.net_value), 2) AS rounding_diff
FROM sem.order_items_explore e
JOIN bw_lab.fx_rates fx ON fx.currency = e.doc_currency AND fx.rate_date = e.created_date
WHERE e.is_booked AND e.created_year = 2025
GROUP BY ALL ORDER BY group_ccy_usd DESC;

-- 8b. Report in a chosen currency: the dataset carries a reporting_currency column; a REQUIRED single-select
--     filter on it plays the role of the BEx currency-translation variable.
CREATE OR REPLACE VIEW sem.order_items_reporting_ccy AS
SELECT e.*,
       fx.currency                                     AS reporting_currency,
       CAST(round(e.net_value / fx.usd_per_unit, 2) AS DECIMAL(16,2)) AS net_value_reporting
FROM sem.order_items_explore e
JOIN bw_lab.fx_rates fx ON fx.rate_date = e.created_date
WHERE fx.currency IN ('USD', 'EUR', 'GBP', 'JPY');

SELECT reporting_currency, SUM(net_value_reporting) AS revenue_2025
FROM sem.order_items_reporting_ccy
WHERE is_booked AND created_year = 2025
GROUP BY ALL ORDER BY reporting_currency;

-- 8c. The Liquid-parameter equivalent in Superset SQL Lab (Jinja). Paste this into SQL Lab, open
--     "... -> Parameters" and enter {"ccy": "EUR", "kpi": "orders"}. Requires ENABLE_TEMPLATE_PROCESSING.
--
-- SELECT e.created_month,
--        {% if kpi == 'orders' %} COUNT(DISTINCT e.order_id)
--        {% else %} round(SUM(e.net_value / fx.usd_per_unit), 2) {% endif %} AS kpi_value
-- FROM sem.order_items_explore e
-- JOIN bw_lab.fx_rates fx ON fx.rate_date = e.created_date AND fx.currency = '{{ ccy }}'
-- WHERE e.is_booked AND e.created_year = 2025
-- GROUP BY 1 ORDER BY 1
