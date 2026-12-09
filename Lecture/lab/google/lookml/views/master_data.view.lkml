# Master data views (~ InfoObjects with attributes and texts)

view: customers {
  sql_table_name: `thelook.customers` ;;
  dimension: customer_id {
    primary_key: yes
    type: number
    sql: ${TABLE}.customer_id ;;
  }
  dimension: customer_name {
    type: string
    sql: ${TABLE}.customer_name ;;
  }
  dimension: country_code {
    hidden: yes
    type: string
    sql: ${TABLE}.country_code ;;
  }
  dimension: traffic_source {
    type: string
    sql: ${TABLE}.traffic_source ;;
  }
  measure: count {
    type: count
  }
}

view: countries {
  sql_table_name: `thelook.countries` ;;
  dimension: country_code {
    primary_key: yes
    type: string
    sql: ${TABLE}.country_code ;;
  }
  dimension: country {
    type: string
    sql: ${TABLE}.country ;;
  }
  dimension: region {
    type: string
    sql: ${TABLE}.region ;;
    drill_fields: [country]
  }
  dimension: currency {
    type: string
    sql: ${TABLE}.currency ;;
  }
}

view: products {
  sql_table_name: `thelook.products` ;;
  dimension: product_id {
    primary_key: yes
    type: number
    sql: ${TABLE}.product_id ;;
  }
  dimension: product_name {
    type: string
    sql: ${TABLE}.product_name ;;
  }
  dimension: brand {
    type: string
    sql: ${TABLE}.brand ;;
    drill_fields: [product_name]
  }
  dimension: category {
    type: string
    sql: ${TABLE}.category ;;
    drill_fields: [brand, product_name]
  }
  dimension: department {
    type: string
    sql: ${TABLE}.department ;;
    drill_fields: [category]
  }
}

# E08: daily FX rates (~ TCURR). Joined on date and on the currency chosen by the parameter.
view: fx_rates {
  sql_table_name: `bw_lab.fx_rates` ;;
  dimension: pk {
    primary_key: yes
    hidden: yes
    sql: CONCAT(${TABLE}.currency, '|', CAST(${TABLE}.rate_date AS STRING)) ;;
  }
  dimension: rate_date {
    type: date
    datatype: date
    sql: ${TABLE}.rate_date ;;
  }
  dimension: currency {
    type: string
    sql: ${TABLE}.currency ;;
  }
  dimension: usd_per_unit {
    type: number
    sql: ${TABLE}.usd_per_unit ;;
  }
}
