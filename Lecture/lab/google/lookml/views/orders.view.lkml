# ~ the sales-document header. shipping_cost lives at HEADER grain (the fanout trap of E02).
view: orders {
  sql_table_name: `thelook.orders` ;;

  dimension: order_id {
    primary_key: yes                 # E02: without it, total_shipping inflates after the join to items
    type: number
    sql: ${TABLE}.order_id ;;
  }
  dimension: customer_id {
    hidden: yes
    type: number
    sql: ${TABLE}.customer_id ;;
  }
  dimension: status {
    type: string
    sql: ${TABLE}.status ;;
  }
  dimension: is_booked {
    description: "Not Cancelled or Returned"
    type: yesno
    sql: ${status} NOT IN ('Cancelled', 'Returned') ;;
  }

  # created_at is stored in UTC
  dimension_group: created {
    type: time
    timeframes: [raw, date, month, year, fiscal_quarter, fiscal_year]
    sql: ${TABLE}.created_at ;;
    convert_tz: no
  }

  # E11: the BW posting date. BW booked on Central European time (UTC+1; DST ignored in the lab).
  dimension_group: posting {
    type: time
    timeframes: [date, month, year]
    sql: TIMESTAMP_ADD(${TABLE}.created_at, INTERVAL 1 HOUR) ;;
    convert_tz: no
  }

  dimension: shipping_cost {
    hidden: yes
    type: number
    sql: ${TABLE}.shipping_cost ;;
  }
  measure: total_shipping {
    description: "Header grain. Stays right after the join to items thanks to symmetric aggregates."
    type: sum
    sql: ${shipping_cost} ;;
    value_format_name: decimal_2
  }
  measure: count {
    type: count
  }
}
