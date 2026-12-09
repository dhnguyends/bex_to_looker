# Model: the governed entry point (~ the InfoProviders a BEx query may use)
connection: "bq_lab"                 # a BigQuery connection to your project, with PDTs enabled (scratch: looker_scratch)
include: "/views/*.view.lkml"

fiscal_month_offset: 3               # E04: the fiscal year starts in April
week_start_day: monday

datagroup: daily {
  sql_trigger: SELECT CURRENT_DATE() ;;
  max_cache_age: "24 hours"
}
persist_with: daily

# E09 column security (~ hiding cost key figures): only the finance department sees cost and margin
access_grant: can_see_cost {
  user_attribute: department
  allowed_values: ["finance"]
}

explore: order_items {
  label: "Sales"
  description: "One row per order item. Booked orders by default."

  # ~ the BEx fixed restriction, but the user may change it
  always_filter: {
    filters: [orders.is_booked: "Yes"]
  }

  # E09 row security (~ analysis authorizations). Users who see everything get allowed_region = "%, NULL".
  access_filter: {
    field: countries.region
    user_attribute: allowed_region
  }

  # E02: every join declares its cardinality, every view has a primary key -> symmetric aggregates
  join: orders {
    type: left_outer
    relationship: many_to_one
    sql_on: ${order_items.order_id} = ${orders.order_id} ;;
  }
  join: customers {
    type: left_outer
    relationship: many_to_one
    sql_on: ${orders.customer_id} = ${customers.customer_id} ;;
  }
  join: countries {
    type: left_outer
    relationship: many_to_one
    sql_on: ${customers.country_code} = ${countries.country_code} ;;
  }
  join: products {
    type: left_outer
    relationship: many_to_one
    sql_on: ${order_items.product_id} = ${products.product_id} ;;
  }
  # E06: the flattened sales-organisation hierarchy
  join: org_hier_flat {
    type: left_outer
    relationship: many_to_one
    sql_on: ${customers.country_code} = ${org_hier_flat.leaf_id} ;;
  }
  # E08: currency translation; the parameter picks the target currency
  join: fx_rates {
    type: left_outer
    relationship: many_to_one
    sql_on: fx_rates.rate_date = DATE(${orders.created_raw})
      AND fx_rates.currency = '{% parameter order_items.reporting_currency %}' ;;
  }

  # E10: aggregate awareness (~ a BW aggregate). Used automatically when a query fits it.
  # region is in the rollup on purpose: the access_filter field must be in it, or Looker skips the rollup.
  aggregate_table: month_category_region {
    query: {
      dimensions: [orders.created_month, products.category, countries.region]
      measures: [order_items.revenue]
      filters: [orders.is_booked: "Yes"]
    }
    materialization: {
      datagroup_trigger: daily
    }
  }
}

# E05: exception aggregation over customer x month
explore: customer_monthly {
  label: "Customer x month"
}

# E07: stock (non-cumulative key figure)
explore: stock_daily {
  label: "Stock"
  join: products {
    type: left_outer
    relationship: many_to_one
    sql_on: ${stock_daily.product_id} = ${products.product_id} ;;
  }
}

# ---------------------------------------------------------------------------------------------
# E11: reconciliation with the BEx results, as LookML tests (IDE: "Run LookML Tests").
# Run them as a developer whose allowed_region is %, otherwise the access filter changes the totals.
# The cuts use the BW posting date (CET). Change orders.posting_* to orders.created_* to see them fail.
# ---------------------------------------------------------------------------------------------
test: fy2024_revenue_matches_bex {
  explore_source: order_items {
    column: revenue { field: order_items.revenue }
    filters: [orders.is_booked: "Yes", orders.posting_date: "2024/04/01 to 2025/04/01"]
  }
  assert: matches_bex {
    expression: abs(${order_items.revenue} - 3841609.75) < 0.01 ;;
  }
}

test: jan2025_amer_matches_bex {
  explore_source: order_items {
    column: revenue { field: order_items.revenue }
    filters: [orders.is_booked: "Yes", orders.posting_date: "2025/01/01 to 2025/02/01", countries.region: "AMER"]
  }
  assert: matches_bex {
    expression: abs(${order_items.revenue} - 153486.42) < 0.01 ;;
  }
}

test: jan2025_apac_matches_bex {
  explore_source: order_items {
    column: revenue { field: order_items.revenue }
    filters: [orders.is_booked: "Yes", orders.posting_date: "2025/01/01 to 2025/02/01", countries.region: "APAC"]
  }
  assert: matches_bex {
    expression: abs(${order_items.revenue} - 80040.05) < 0.01 ;;
  }
}

test: jan2025_emea_matches_bex {
  explore_source: order_items {
    column: revenue { field: order_items.revenue }
    filters: [orders.is_booked: "Yes", orders.posting_date: "2025/01/01 to 2025/02/01", countries.region: "EMEA"]
  }
  assert: matches_bex {
    expression: abs(${order_items.revenue} - 154355.20) < 0.01 ;;
  }
}

test: distinct_orders_2025_matches_bex {
  explore_source: order_items {
    column: order_count { field: order_items.order_count }
    filters: [orders.is_booked: "Yes", orders.posting_year: "2025"]
  }
  assert: matches_bex {
    expression: ${order_items.order_count} = 12569 ;;
  }
}
