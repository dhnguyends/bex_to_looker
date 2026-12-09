# Persistent derived tables (PDTs): Looker builds them in looker_scratch and rebuilds them on the datagroup.

# ---------- E05: exception aggregation, reference grain customer x month ----------
view: customer_monthly {
  derived_table: {
    sql:
      SELECT o.customer_id,
             DATE_TRUNC(DATE(o.created_at), MONTH) AS created_month,
             SUM(i.net_value)                       AS monthly_revenue,
             COUNT(DISTINCT o.order_id)             AS orders
      FROM `thelook.order_items` i
      JOIN `thelook.orders` o ON o.order_id = i.order_id
      WHERE o.status NOT IN ('Cancelled', 'Returned')
      GROUP BY 1, 2 ;;
    datagroup_trigger: daily
  }
  dimension: pk {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.customer_id AS STRING), '|', CAST(${TABLE}.created_month AS STRING)) ;;
  }
  dimension: customer_id {
    type: number
    sql: ${TABLE}.customer_id ;;
  }
  dimension_group: created {
    type: time
    timeframes: [month, year]
    datatype: date
    sql: ${TABLE}.created_month ;;
    convert_tz: no
  }
  measure: avg_monthly_revenue_per_active_customer {
    description: "BW exception aggregation AVG over customer x month"
    type: average
    sql: ${TABLE}.monthly_revenue ;;
    value_format_name: decimal_2
  }
  measure: active_customers {
    type: count_distinct
    sql: ${customer_id} ;;
  }
  measure: customer_months {
    type: count
  }
}

# ---------- E06: unbalanced parent-child hierarchy, flattened into level columns ----------
view: org_hier_flat {
  derived_table: {
    sql:
      WITH RECURSIVE h AS (
        SELECT node_id, node_name, 1 AS lvl, [node_name] AS path
        FROM `bw_lab.org_hier`
        WHERE parent_id IS NULL
        UNION ALL
        SELECT c.node_id, c.node_name, h.lvl + 1, ARRAY_CONCAT(h.path, [c.node_name])
        FROM `bw_lab.org_hier` c
        JOIN h ON c.parent_id = h.node_id
      )
      SELECT node_id AS leaf_id,
             lvl     AS leaf_level,
             path[SAFE_OFFSET(0)] AS level_1,
             COALESCE(path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_2,
             COALESCE(path[SAFE_OFFSET(2)], path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_3,
             COALESCE(path[SAFE_OFFSET(3)], path[SAFE_OFFSET(2)], path[SAFE_OFFSET(1)], path[SAFE_OFFSET(0)]) AS level_4
      FROM h
      WHERE node_id NOT IN (SELECT parent_id FROM `bw_lab.org_hier` WHERE parent_id IS NOT NULL) ;;
    datagroup_trigger: daily
  }
  dimension: leaf_id {
    primary_key: yes
    hidden: yes
    type: string
    sql: ${TABLE}.leaf_id ;;
  }
  dimension: level_2 {
    label: "Sales org: region"
    type: string
    sql: ${TABLE}.level_2 ;;
    drill_fields: [level_3]
  }
  dimension: level_3 {
    label: "Sales org: sub-region"
    type: string
    sql: ${TABLE}.level_3 ;;
    drill_fields: [level_4]
  }
  dimension: level_4 {
    label: "Sales org: country"
    description: "Short branches are filled down (UK, Brazil, Japan, Australia, India)"
    type: string
    sql: ${TABLE}.level_4 ;;
  }
}

# ---------- E07: non-cumulative key figure, daily stock snapshot ----------
view: stock_daily {
  derived_table: {
    sql:
      WITH days AS (
        SELECT d AS snapshot_date
        FROM UNNEST(GENERATE_DATE_ARRAY('2023-01-01', '2025-12-31')) AS d
      ), mv AS (
        SELECT product_id, movement_date, SUM(qty) AS qty
        FROM `thelook.stock_movements`
        GROUP BY 1, 2
      ), grid AS (
        SELECT p.product_id, d.snapshot_date
        FROM `thelook.products` p CROSS JOIN days d
      )
      SELECT g.product_id,
             g.snapshot_date,
             SUM(COALESCE(mv.qty, 0)) OVER (PARTITION BY g.product_id ORDER BY g.snapshot_date) AS units_on_hand,
             g.snapshot_date = LAST_DAY(g.snapshot_date) AS is_period_end
      FROM grid g
      LEFT JOIN mv ON mv.product_id = g.product_id AND mv.movement_date = g.snapshot_date ;;
    datagroup_trigger: daily
    partition_keys: ["snapshot_date"]
  }
  dimension: pk {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.product_id AS STRING), '|', CAST(${TABLE}.snapshot_date AS STRING)) ;;
  }
  dimension: product_id {
    hidden: yes
    type: number
    sql: ${TABLE}.product_id ;;
  }
  dimension_group: snapshot {
    type: time
    timeframes: [date, month, year]
    datatype: date
    sql: ${TABLE}.snapshot_date ;;
    convert_tz: no
  }
  dimension: is_period_end {
    description: "Last day of the month: use with month-level reports"
    type: yesno
    sql: ${TABLE}.is_period_end ;;
  }
  measure: closing_stock {
    description: "Units on hand on the last day of the month (sum across products, one day only)"
    type: sum
    sql: ${TABLE}.units_on_hand ;;
    filters: [is_period_end: "yes"]
  }
  measure: total_units {
    hidden: yes
    type: sum
    sql: ${TABLE}.units_on_hand ;;
  }
  measure: days {
    hidden: yes
    type: count_distinct
    sql: ${TABLE}.snapshot_date ;;
  }
  measure: average_daily_stock {
    type: number
    sql: ${total_units} / NULLIF(${days}, 0) ;;
    value_format_name: decimal_0
  }
  measure: stock_summed_over_days {
    label: "Stock summed over days (WRONG, for teaching)"
    type: sum
    sql: ${TABLE}.units_on_hand ;;
  }
}
