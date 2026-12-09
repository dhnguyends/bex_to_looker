# Lab Workbook: From BEx to LookML, emulated with DuckDB and Superset

Twelve exercises that follow the course roadmap. Exercise 2 is done **in class** (8 minutes). The others are homework, about 6–8 hours in total.

Conventions:
- "Booked" means the order status is not Cancelled or Returned. Use the `is_booked` column of `sem.order_items_explore`.
- Amounts are in USD (group currency) unless stated otherwise.
- **Checkpoints** are the verified results. Your numbers must match to the cent.

| # | Exercise | Roadmap phase | Looker concept | BW anchor | Tool |
|---|---|---|---|---|---|
| 1 | Warm-up: a BEx query as SQL | 0 | SQL tab of an Explore | OLAP-generated SQL | DuckDB |
| 2 | **Fanout & symmetric aggregates** (in class) | 2 | `primary_key`, `relationship` | CompositeProvider join | DuckDB |
| 3 | Measures: RKF, CKF, ratio of sums | 2 | `filters:`, `type: number` | RKF / CKF | DuckDB + Superset metrics |
| 4 | Fiscal year and YoY | 2 | `dimension_group`, `period_over_period` | 0FISCYEAR, offset variables | DuckDB + Superset |
| 5 | Exception aggregation | 3 | Derived table / PDT | Exception aggregation | DuckDB |
| 6 | Unbalanced hierarchy | 3 | Level columns + `drill_fields` | External hierarchy | DuckDB + Superset |
| 7 | Non-cumulative stock | 3 | Snapshot + period-end measure | Non-cumulative KF | DuckDB |
| 8 | Currency and parameters | 3 | FX join + `parameter`/Liquid | Currency translation, formula variable | DuckDB + Superset Jinja |
| 9 | Row/column security | 5 | `access_filter`, `access_grant` | Analysis authorizations | DuckDB + Superset RLS |
| 10 | Partitioning and aggregate tables | 5 | PDT, `aggregate_table` | Aggregates / BWA | DuckDB |
| 11 | Reconciliation as tests | 3 / 5 | `test:` blocks | Query reconciliation | DuckDB + `run_tests.py` |
| 12 | Dashboard | 4 | Dashboards, filters, drill | WAD / AO / SAC story | Superset |

---

## Exercise 1: Warm-up, a BEx query as SQL (20 min)

**Why:** every Looker Explore has a SQL tab. Reading it is the most important debugging habit, so you must be fluent in the SQL it generates.

**Tasks** (on `sem.order_items_explore`, booked orders, calendar year 2025):
1. Revenue and distinct orders by month.
2. Revenue by category with its share of the total (a window function over an aggregate, like BEx "% of result").
3. Top 10 products by revenue using `RANK()` and `QUALIFY` (BEx condition "Top 10").

**Hint:** DuckDB does not allow `QUALIFY` together with `GROUP BY ALL`; list the grouping columns.

**Checkpoints:** Jan 2025 revenue **387,756.10** with **880** orders · Shoes is the top category at **14.7 %** · the top product is *Shoes Kinto #171* at **63,977.79**.

---

## Exercise 2: Fanout and symmetric aggregates (IN CLASS, 8 min)

**Why:** the most common cause of wrong numbers in Looker. A header-level key figure is summed after joining to a lower grain.

**Tasks:**
1. Sum `shipping_cost` from `thelook.orders` for booked orders. This is the truth.
2. Join `thelook.orders` to `thelook.order_items` and sum `shipping_cost` again. What happened?
3. Compute the inflation factor. What business quantity does it equal?
4. Fix it **two ways**:
   (a) aggregate each table at its own grain, then combine;
   (b) reproduce Looker's symmetric aggregate: `SUM(DISTINCT pk * 10^9 + cents) - SUM(DISTINCT pk * 10^9)`.

**Checkpoints:** truth **224,229.27** · inflated **560,729.25** · factor **2.501** (= average items per order) · both fixes return **224,229.27**.

**Discussion:** in LookML you never write fix (b) yourself. Looker generates it **only if** every view has a correct `primary_key` and every join a correct `relationship`. What breaks if `relationship: many_to_one` is declared on a join that is really one-to-many?

---

## Exercise 3: Measures, restricted and calculated key figures (30 min)

**Tasks:**
1. In one query by category (2025, booked), compute: revenue (basic KF); revenue of status *Complete* and revenue of department *Women* (RKFs, via `SUM(CASE WHEN …)`); distinct orders; average order value; gross margin %.
2. Compute gross margin two ways: `AVG((net - cost)/net)` vs `(SUM(net) - SUM(cost)) / SUM(net)`. Which one matches finance, and why?
3. **Superset:** Datasets → + Dataset → database *BW Lab (DuckDB)*, schema `sem`, table `order_items_explore`. Then Edit dataset → **Metrics** → add `revenue`, `revenue_complete`, `orders`, `avg_order_value` and `gross_margin_pct` (the SQL expressions are in `solutions/E03_measures_rkf_ckf.sql`). Build a Table chart by category with these metrics.

**Checkpoints:** Shoes revenue **835,636.82**, Complete **650,586.08**, Women **538,195.23** · margin: average of ratios **41.32 %** (wrong) vs ratio of sums **43.98 %** (right) · average line value **179.26** vs average order value **450.84**.

**Reflection:** the Superset dataset with metrics is your "view file". What does it give you that saved SQL queries do not? *(Reuse, one definition, governance.)*

---

## Exercise 4: Fiscal year and prior-year comparison (30 min)

**Tasks:**
1. Revenue by `fiscal_year` (April start, labelled by start year: FY2024 = Apr 2024–Mar 2025). Why does FY2022 exist with only 3 months of data?
2. Monthly revenue in 2025 with the same month of the prior year and YoY %. **Join on the date** (`created_month - INTERVAL 1 YEAR`), not on `LAG(…, 12)`.
3. Count products with missing months. Explain why `LAG(revenue, 12)` would be wrong for them.
4. **Superset:** Line chart, x = `created_month`, metric `revenue`, Advanced analytics → Time comparison "1 year ago", Calculation type "Percentage change".

**Checkpoints:** FY2024 revenue (UTC dates) **3,842,646.09** · Jan 2025 **387,756.10** vs Jan 2024 **177,365.18** = **+118.6 %** · **236 of 240** products have at least one month without sales (the fewest: 29 of 36 months).

---

## Exercise 5: Exception aggregation via a derived table (30 min)

**BW anchor:** a key figure with exception aggregation *Average* over the reference characteristics customer × month.

**Tasks:**
1. Materialise `looker_scratch.customer_monthly` (customer × month, booked revenue). This is a PDT.
2. Average monthly revenue per active customer in 2025.
3. Compute `SUM(revenue) / COUNT(DISTINCT customer) / 12` and `AVG(line value)`. Explain in one sentence each why they differ from task 2.
4. Count customers with more than 3 booked orders in 2025.

**Checkpoints:** **534.86** per active customer-month (2,951 customers, 10,593 customer-months) · the naive per-calendar-month figure is **159.99** · average line value **179.26** · **1,821** customers with more than 3 orders.

---

## Exercise 6: Flatten an unbalanced hierarchy (30 min)

**Tasks:**
1. Inspect `bw_lab.org_hier` (parent-child). Which leaves sit at level 3, and which at level 4?
2. With `WITH RECURSIVE`, build `bw_lab.org_hier_flat` with columns `level_1 … level_4`, filling down short branches.
3. Report 2025 revenue with node totals using `GROUP BY ROLLUP(level_2, level_3, level_4)`.
4. Create view `sem.order_items_hier` and, in **Superset**, build a **Sunburst** (hierarchy level_2 → level_3 → level_4, metric revenue). Then try right-click → **Drill by** on a bar chart.

**Checkpoints:** leaves at level 3: UK, BR, JP, AU, IN · total 2025 revenue **5,665,732.16** · EMEA **2,289,575.18** (DACH 818,296.84, Western Europe 794,547.91, United Kingdom 676,730.43).

**Discussion:** Looker has no hierarchy-node object. Which BEx hierarchy features are lost (e.g. time-dependent hierarchies, posted nodes, "expand to level")? Put them in the migration risk register.

---

## Exercise 7: Non-cumulative key figure, stock (30 min)

**Tasks:**
1. Build `looker_scratch.stock_daily`: a daily running balance per product from `thelook.stock_movements`, with an `is_period_end` flag.
2. Show the **wrong** monthly "stock" obtained by summing daily balances.
3. Show the **right** closing stock (period-end value) and the average daily stock per month in 2025.
4. Closing stock by category on 31 Dec 2025. Why is summing across products fine but summing across days wrong?

**Checkpoints:** Dec 2025: summed (wrong) **2,264,947** vs closing stock **73,650** · average daily stock Dec 2025 **73,063** · Active is the largest category at year end (**9,652** units).

---

## Exercise 8: Currency translation and parameters (40 min)

**Tasks:**
1. Reconcile document-currency amounts back to USD at the daily rate (`bw_lab.fx_rates`, `usd_per_unit`). The differences are rounding, never more than a few cents per currency.
2. Create `sem.order_items_reporting_ccy` with a `reporting_currency` column (USD, EUR, GBP, JPY) and `net_value_reporting`. In Superset, add a native filter on `reporting_currency` set to **single value + required** (the BEx currency-translation variable).
3. **Superset SQL Lab (Jinja):** paste the query from `solutions/E08_currency_parameters.sql` (section 8c), open **… → Parameters** and enter `{"ccy": "EUR", "kpi": "orders"}`. Switch `kpi` to `revenue`. This is LookML Liquid `{% parameter %}` / `{% if %}`.

**Checkpoints:** 2025 revenue in EUR **5,279,721.31**, GBP **4,456,577.21**, USD **5,665,732.16** · SQL Lab with `ccy=EUR, kpi=revenue` gives Jan 2025 = **372,957.16**; with `kpi=orders` gives **880**.

**Warning to discuss:** without the required filter, the reporting-currency dataset multiplies every row by four currencies. In Looker you would use a `parameter` instead of a multiplying join.

---

## Exercise 9: Row- and column-level security (30 min)

**Tasks:**
1. Inspect `bw_lab.user_attributes` (user → allowed region, department).
2. Emulate `access_filter` in SQL: join the explore to the attributes with `region LIKE allowed_region`. Show revenue per user.
3. Emulate `access_grant`: create `sem.order_items_explore_sales` without `cost_value`.
4. **Superset:** create role **Sales_EMEA** (copy Gamma permissions + access to the dataset). Add a **Row Level Security** rule: Regular, table `order_items_explore`, role Sales_EMEA, clause `region = 'EMEA'`. Create user *anna* with that role and log in as anna.
5. **Advanced:** one rule driven by attributes, the true `access_filter` equivalent:
   `EXISTS (SELECT 1 FROM bw_lab.user_attributes ua WHERE ua.user_name = '{{ current_username() }}' AND region LIKE ua.allowed_region)`

**Checkpoints:** anna sees only EMEA **2,289,575.18** · bruno only AMER **2,209,380.11** · admin ('%') sees all three regions.

---

## Exercise 10: Partition pruning and aggregate tables (30 min)

Run from the `lab/` folder, on a **local disk**.

**Tasks:**
1. Export the explore to Parquet partitioned by year (`COPY … (FORMAT parquet, PARTITION_BY (yr))`).
2. `EXPLAIN ANALYZE` a 2025 sum filtered on the partition column `yr`, then on `created_date`. Compare **files read**, not milliseconds.
3. Build the aggregate table `looker_scratch.agg_month_category_region` and prove it returns the same 2025 revenue as the base table.
4. Show why the aggregate cannot answer "distinct orders": sum the monthly × category distinct counts and compare with the true distinct count.

**Checkpoints:** partition filter reads **1 of 3** files; the non-partition filter reads **3** · rollup = base = **5,665,732.16** · summed distincts **27,957** vs true **12,567**.

**Link to Looker:** `aggregate_table` routes queries automatically, but only when the query's dimensions, measures **and filters (including access filters)** can be served from the rollup. `count_distinct` measures can only be served when the query matches the rollup's dimensions exactly.

---

## Exercise 11: Reconciliation as a regression test (40 min)

**Story:** finance gives you the BEx results in `bw_lab.bex_reference`. Your semantic layer must match them before go-live.

**Tasks:**
1. Run `python run_tests.py tests/E11_reconciliation_naive.sql`. Which cuts fail? By how much?
2. Investigate: compare `created_at` (UTC) with the BW posting date. *Hint: look at orders created between 23:00 and 24:00 UTC.*
3. Fix the **model**, not each query: add a `posting_date_cet` dimension to a semantic view, rewrite the test against it, and make all five cuts pass.
4. Why does the EMEA cut pass in the naive version? What does that teach about choosing test cuts?

**Checkpoints:** naive run **1 passed, 4 failed** (FY2024 off by **+1,036.34**, APAC Jan 2025 by **−118.20**) · fixed run **5 passed, 0 failed**.

---

## Exercise 12: Dashboard, the "Looker Studio" of the lab (60 min)

Build **"Sales Analysis 2025"** in Superset on `sem.order_items_explore` (with the metrics from Exercise 3) and `sem.order_items_hier` (Exercise 6):

1. **KPI row:** Big Number with trendline for revenue, orders and average order value (dataset `sem.daily_kpis` from `solutions/E12_dashboard_views.sql`).
2. **Trend:** Line chart of revenue by month with a 1-year time comparison.
3. **Breakdown:** Bar chart by category (enable cross-filtering); Sunburst by sales-org hierarchy.
4. **Detail:** Table with order lines; use **Drill to detail** from the bar chart.
5. **Filters:** native filters for fiscal year, region and status, with sensible defaults. Make "booked only" the default.
6. **Design rules (from the lecture):** one question per dashboard; KPI row → trend → breakdown → detail; chart titles state the insight; no pies with more than 5 slices.

**Stretch:** Settings → **Alerts & Reports** needs a Celery worker and a mail server, which this single-container lab does not run. Write down how you would schedule the PDF bursting from roadmap Phase 4, and what the Looker equivalent is (schedules + user attributes).

---

## Submission checklist
- [ ] Exercises 1–11: your SQL files, with the checkpoint values reproduced.
- [ ] Exercise 11: test output showing **5 passed**, plus your root-cause note.
- [ ] Exercise 12: dashboard export (Dashboards → … → Export) and one screenshot.
- [ ] One page: "Three things that would break if we ported our BEx queries to Looker one-to-one."
