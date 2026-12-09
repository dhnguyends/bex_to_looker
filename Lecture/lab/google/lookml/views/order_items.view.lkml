# ~ the sales-document item ADSO: one row per order item, amounts in USD (group currency)
view: order_items {
  sql_table_name: `thelook.order_items` ;;

  dimension: item_id {
    primary_key: yes
    type: number
    sql: ${TABLE}.item_id ;;
  }
  dimension: order_id {
    hidden: yes
    type: number
    sql: ${TABLE}.order_id ;;
  }
  dimension: product_id {
    hidden: yes
    type: number
    sql: ${TABLE}.product_id ;;
  }
  dimension: quantity {
    type: number
    sql: ${TABLE}.quantity ;;
  }
  dimension: doc_currency {
    label: "Document currency"
    type: string
    sql: ${TABLE}.doc_currency ;;
  }
  dimension: net_value {
    hidden: yes
    type: number
    sql: ${TABLE}.net_value ;;
  }
  dimension: cost_value {
    hidden: yes
    type: number
    sql: ${TABLE}.cost_value ;;
    required_access_grants: [can_see_cost]
  }

  # ---------- E03: basic, restricted (RKF) and calculated (CKF) key figures ----------
  measure: revenue {
    description: "Net revenue in USD"
    type: sum
    sql: ${net_value} ;;
    value_format_name: decimal_2
  }
  measure: revenue_complete {
    description: "RKF: revenue of orders with status Complete"
    type: sum
    sql: ${net_value} ;;
    filters: [orders.status: "Complete"]
    value_format_name: decimal_2
  }
  measure: revenue_women {
    description: "RKF: revenue of the Women department"
    type: sum
    sql: ${net_value} ;;
    filters: [products.department: "Women"]
    value_format_name: decimal_2
  }
  measure: order_count {
    type: count_distinct
    sql: ${order_id} ;;
  }
  measure: avg_order_value {
    description: "CKF: revenue / orders"
    type: number
    sql: ${revenue} / NULLIF(${order_count}, 0) ;;
    value_format_name: decimal_2
  }
  measure: avg_line_value {
    type: average
    sql: ${net_value} ;;
    value_format_name: decimal_2
  }
  measure: cogs {
    type: sum
    sql: ${cost_value} ;;
    value_format_name: decimal_2
    required_access_grants: [can_see_cost]
  }
  measure: gross_margin_pct {
    description: "CKF: ratio of sums. This is what finance reports."
    type: number
    sql: (${revenue} - ${cogs}) / NULLIF(${revenue}, 0) ;;
    value_format_name: percent_2
    required_access_grants: [can_see_cost]
  }
  measure: margin_avg_of_line_ratios {
    label: "Margin, average of line ratios (WRONG, for teaching)"
    type: average
    sql: (${net_value} - ${cost_value}) / NULLIF(${net_value}, 0) ;;
    value_format_name: percent_2
    required_access_grants: [can_see_cost]
  }

  # ---------- E04: same period last year (period-over-period measures, recent Looker releases) ----------
  measure: revenue_last_year {
    type: period_over_period
    based_on: revenue
    based_on_time: orders.created_year
    period: year
    kind: previous
    value_format_name: decimal_2
  }
  measure: revenue_yoy_change {
    type: period_over_period
    based_on: revenue
    based_on_time: orders.created_year
    period: year
    kind: relative_change
    value_format_name: percent_1
  }

  # ---------- E08: currency translation and a KPI switch (~ BEx formula variable) ----------
  parameter: reporting_currency {
    type: unquoted
    allowed_value: { value: "USD" }
    allowed_value: { value: "EUR" }
    allowed_value: { value: "GBP" }
    allowed_value: { value: "JPY" }
    default_value: "EUR"
  }
  measure: revenue_reporting {
    label_from_parameter: reporting_currency
    description: "Revenue translated at the daily rate into the chosen reporting currency"
    type: sum
    sql: CAST(ROUND(${net_value} / ${fx_rates.usd_per_unit}, 2) AS NUMERIC) ;;
    value_format_name: decimal_2
  }
  parameter: kpi {
    type: unquoted
    allowed_value: { value: "revenue" }
    allowed_value: { value: "orders" }
    default_value: "revenue"
  }
  measure: kpi_value {
    label_from_parameter: kpi
    type: number
    sql: {% if kpi._parameter_value == 'orders' %} ${order_count} {% else %} ${revenue_reporting} {% endif %} ;;
    value_format_name: decimal_2
  }
}
