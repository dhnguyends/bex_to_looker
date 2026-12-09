"""Side-by-side lab content: for each exercise, the open stack (DuckDB + Superset) and Google Cloud (BigQuery + Looker).

build(lab_dir) -> list of exercise dicts for content.json. LookML snippets are cut from the real files in lab/google/lookml,
BigQuery from lab/google/sql/bigquery_solutions.sql, so the web app never drifts from the kit.
"""
import re
from pathlib import Path

import markdown

M = "bw_lab.model.lkml"
OI, OR, MD, DT = ("views/order_items.view.lkml", "views/orders.view.lkml",
                  "views/master_data.view.lkml", "views/derived_tables.view.lkml")

EX = {
    1: dict(
        bw="OLAP-generated SQL", concept="The SQL tab of an Explore",
        superset=["SQL Lab → database BW Lab (DuckDB) → paste the three queries and run them.",
                  "Optional: Save → Save dataset on query 1b, then chart it as a bar chart."],
        lookml=[(OI, "measure: revenue {"), (OI, "measure: order_count {")],
        looker=["Explore → Sales. Pick Orders › Created Month, Order Items › Revenue and Order Count. Filter Orders › Created Year = 2025. Run.",
                "Open the SQL tab and read what Looker wrote. Compare it with your DuckDB query.",
                "Swap the month for Products › Category, then add a table calculation <code>${order_items.revenue} / sum(${order_items.revenue})</code> formatted as a percent. That is BEx \"% of result\".",
                "Top 10: Products › Product Name + Revenue, sort Revenue descending, row limit 10."],
        diff="On the open stack you write the SQL. In Looker you pick fields and Looker writes the SQL, but the SQL tab is still where you debug.",
    ),
    2: dict(
        bw="CompositeProvider join", concept="<code>primary_key</code> + <code>relationship</code> → symmetric aggregates",
        superset=["Nothing to click: Superset has no symmetric aggregates.",
                  "That is the point of the exercise. On the open stack you must write fix (a) or (b) yourself, in every dataset that mixes grains."],
        lookml=[(OR, "dimension: order_id {"), (OR, "measure: total_shipping {"), (M, "join: orders {")],
        looker=["Explore → Sales. Select Orders › Total Shipping alone: <b>224,229.27</b>.",
                "Add Order Items › Revenue (the query now joins items). Total Shipping stays <b>224,229.27</b>.",
                "Open the SQL tab: Looker wrote <code>SUM(DISTINCT …)</code> with a hash of the primary key. That is your fix (b), generated.",
                "In Development Mode, delete <code>primary_key: yes</code> from orders.order_id, rerun, and read the SQL and the warning. Then put it back."],
        diff="Same fix, different author. DuckDB: you write SUM(DISTINCT) by hand. Looker writes it for you, but only if every key and relationship is declared correctly.",
    ),
    3: dict(
        bw="RKF / CKF", concept="<code>filters:</code> on a measure, <code>type: number</code>",
        superset=["Datasets → + Dataset → BW Lab (DuckDB), schema <code>sem</code>, table <code>order_items_explore</code>.",
                  "Edit dataset → Metrics: add revenue, revenue_complete, orders, avg_order_value, gross_margin_pct (SQL in the solution file).",
                  "Charts → Table → group by category, add the five metrics, filter created_year = 2025 and is_booked."],
        lookml=[(OI, "measure: revenue_complete {"), (OI, "measure: revenue_women {"), (OI, "measure: avg_order_value {"),
                (OI, "measure: gross_margin_pct {"), (OI, "measure: margin_avg_of_line_ratios {")],
        looker=["Explore → Sales. Products › Category, then Revenue, Revenue Complete, Revenue Women, Order Count, Avg Order Value, Gross Margin %. Filter Created Year = 2025.",
                "Shoes: <b>835,636.82</b> / <b>650,586.08</b> / <b>538,195.23</b>.",
                "Remove Category to get the totals, add Margin, average of line ratios: <b>41.32 %</b> (wrong) vs Gross Margin % <b>43.98 %</b>.",
                "You need department = finance to see the cost fields (Exercise 9)."],
        diff="A Superset metric is a SQL expression on one dataset. A LookML measure is defined once in Git and reused by every Explore, dashboard and API call.",
    ),
    4: dict(
        bw="0FISCYEAR, offset variables", concept="<code>fiscal_month_offset</code>, <code>period_over_period</code>",
        superset=["Charts → Line chart on the dataset: X-axis <code>created_month</code>, metric <code>revenue</code>.",
                  "Advanced analytics → Time comparison: \"1 year ago\", calculation type \"Percentage change\".",
                  "Fiscal year: use the <code>fiscal_year</code> column of the view as a dimension (Superset has no fiscal calendar)."],
        lookml=[(M, "fiscal_month_offset: 3"), (OR, "dimension_group: created {"), (OI, "measure: revenue_last_year {"),
                (OI, "measure: revenue_yoy_change {")],
        looker=["Explore → Sales. Orders › Created Fiscal Year + Revenue. FY2024 should cover Apr 2024 – Mar 2025: check the label against <b>3,842,646.09</b>.",
                "Created Month + Revenue + Revenue Last Year + Revenue YoY Change, filter Created Year = 2025. Jan 2025: <b>387,756.10</b> vs <b>177,365.18</b>, <b>+118.6 %</b>.",
                "If your instance has no <code>period_over_period</code> yet: pivot on Created Year, rows Created Month Name, and a table calculation <code>pivot_offset(${order_items.revenue}, -1)</code>."],
        diff="Both stacks compare by date, not by row position. Looker adds a governed fiscal calendar; in Superset the fiscal year is just a column you computed.",
    ),
    5: dict(
        bw="Exception aggregation", concept="Derived table (PDT) at the reference grain",
        superset=["SQL Lab: run the CREATE TABLE <code>looker_scratch.customer_monthly</code> from the solution.",
                  "Register it as a dataset with metric <code>AVG(monthly_revenue)</code> to chart it. You rebuild it by hand when the data changes."],
        lookml=[(DT, "view: customer_monthly {"), (M, "explore: customer_monthly {")],
        looker=["Explore → Customer x month. Avg Monthly Revenue per Active Customer, Active Customers, Customer Months. Filter Created Year = 2025.",
                "Expect <b>534.86</b>, <b>2,951</b> customers, <b>10,593</b> customer-months.",
                "Admin → Persistent Derived Tables: see the table Looker built in <code>looker_scratch</code> and when the <code>daily</code> datagroup rebuilds it."],
        diff="Same table, different owner. DuckDB: you run CREATE TABLE and remember to refresh it. Looker builds, names and rebuilds the PDT on the datagroup.",
    ),
    6: dict(
        bw="External hierarchy", concept="Level columns + <code>drill_fields</code>",
        superset=["SQL Lab: create <code>bw_lab.org_hier_flat</code> and the view <code>sem.order_items_hier</code> (solution file).",
                  "Charts → Sunburst: hierarchy level_2 → level_3 → level_4, metric revenue, filter 2025.",
                  "On a bar chart by level_2: right-click → Drill by → level_3."],
        lookml=[(DT, "view: org_hier_flat {"), (M, "join: org_hier_flat {")],
        looker=["Explore → Sales. Org Hier Flat › Sales org: region + Revenue, filter Created Year = 2025. EMEA: <b>2,289,575.18</b>.",
                "Click EMEA: the drill menu offers the sub-region (from <code>drill_fields</code>). Drill again to country.",
                "Add all three levels, turn on Subtotals and Totals: total <b>5,665,732.16</b>."],
        diff="Neither stack has a BEx hierarchy node object. Both flatten the tree into level columns; Looker adds drill paths declared in the model.",
    ),
    7: dict(
        bw="Non-cumulative key figure", concept="Daily snapshot + period-end measure",
        superset=["SQL Lab: create <code>looker_scratch.stock_daily</code> (solution file) and run the monthly queries.",
                  "To chart it, register <code>stock_daily</code> as a dataset with a metric that keeps only <code>is_period_end</code> rows."],
        lookml=[(DT, "view: stock_daily {")],
        looker=["Explore → Stock. Snapshot Month + Stock summed over days (WRONG) + Closing Stock + Average Daily Stock, filter Snapshot Year = 2025.",
                "Dec 2025: <b>2,264,947</b> (wrong) vs <b>73,650</b> closing, <b>73,063</b> average.",
                "Products › Category + Closing Stock, Snapshot Date = 2025-12-31: Active <b>9,652</b>.",
                "Try Snapshot Year + Closing Stock and explain why it is wrong: it adds 12 month-ends."],
        diff="The snapshot SQL is the same. Looker lets you wrap the period-end rule in a measure so report builders cannot sum across days by accident.",
    ),
    8: dict(
        bw="Currency translation, formula variable", concept="FX join + <code>parameter</code> / Liquid",
        superset=["SQL Lab: create <code>sem.order_items_reporting_ccy</code>, register it as a dataset.",
                  "Dashboard native filter on <code>reporting_currency</code>: single value, required (else every row counts four times).",
                  "SQL Lab with Jinja: paste query 8c, … → Parameters <code>{\"ccy\": \"EUR\", \"kpi\": \"orders\"}</code>, then switch kpi to revenue."],
        lookml=[(OI, "parameter: reporting_currency {"), (OI, "measure: revenue_reporting {"), (M, "join: fx_rates {"),
                (OI, "parameter: kpi {"), (OI, "measure: kpi_value {")],
        looker=["Explore → Sales. Filter-only field Reporting Currency = EUR. Created Year + Revenue Reporting: 2025 = <b>5,279,721.31</b>.",
                "Set Reporting Currency = GBP: <b>4,456,577.21</b>. The label of the measure follows the parameter.",
                "KPI = orders, Created Month = Jan 2025 → Kpi Value <b>880</b>.",
                "KPI = revenue (EUR), Jan 2025 → <b>372,957.10</b>. SQL Lab gave 372,957.16: the measure rounds every line (as BW does), the Jinja query rounds the total. Same data, different rounding."],
        diff="Jinja and Liquid are the same idea. The Looker parameter lives in the model, so it cannot multiply rows: there is no four-currency join to guard against.",
    ),
    9: dict(
        bw="Analysis authorizations", concept="<code>access_filter</code>, <code>access_grant</code>",
        superset=["Settings → List Roles → + role <b>Sales_EMEA</b> (Gamma permissions + datasource access on the dataset).",
                  "Settings → Row Level Security → + rule: Regular, table order_items_explore, role Sales_EMEA, clause <code>region = 'EMEA'</code>.",
                  "Create user anna with that role, log in as anna. Advanced: one rule with <code>{{ current_username() }}</code>."],
        lookml=[(M, "access_filter: {"), (M, "access_grant: can_see_cost {"), (OI, "dimension: cost_value {")],
        looker=["Admin → User Attributes: create <code>allowed_region</code> (default <code>%, NULL</code>) and <code>department</code> (default sales).",
                "Admin → Users → anna: allowed_region = EMEA. Then … → Sudo as anna.",
                "Explore → Sales: Countries › Region + Revenue, 2025. anna sees only EMEA <b>2,289,575.18</b>; bruno only AMER <b>2,209,380.11</b>.",
                "Cost, COGS and margin fields are invisible to anna (department sales): that is the access grant."],
        diff="Superset secures rows per dataset and role, and hides columns only by making another dataset. Looker filters rows by user attribute and hides single fields.",
    ),
    10: dict(
        bw="Aggregates / BWA", concept="BigQuery partitions + <code>aggregate_table</code>",
        superset=["DuckDB only: export to Parquet partitioned by year, compare <b>files read</b> in EXPLAIN ANALYZE (1 of 3 vs 3).",
                  "Build <code>looker_scratch.agg_month_category_region</code> and point a dataset at it yourself: Superset never routes queries."],
        lookml=[(M, "aggregate_table: month_category_region {")],
        looker=["BigQuery: run 10a, then the two <code>--dry_run</code> queries of 10b and compare the bytes processed.",
                "Explore → Sales: Created Month + Products › Category + Revenue. The SQL tab names the aggregate table: Looker routed the query.",
                "Add Order Count and rerun: the query goes back to the base tables, because distinct counts cannot be rebuilt from the rollup (27,957 vs 12,567)."],
        diff="DuckDB counts files, BigQuery bills bytes. The real difference is routing: Looker picks the rollup on its own; on the open stack you choose the table.",
    ),
    11: dict(
        bw="Query reconciliation", concept="LookML <code>test:</code> blocks",
        superset=["<code>python run_tests.py tests/E11_reconciliation_naive.sql</code> → 1 passed, 4 failed.",
                  "Add <code>posting_date_cet</code> to the semantic view, rewrite the test against it → 5 passed."],
        lookml=[(OR, "dimension_group: posting {"), (M, "test: fy2024_revenue_matches_bex {")],
        looker=["Looker IDE → Run LookML Tests (as a user with allowed_region <code>%, NULL</code>). The five tests use the posting date: 5 pass.",
                "Change <code>orders.posting_date</code> to <code>orders.created_date</code> in two tests and rerun: they fail by +1,036.34 and −118.20.",
                "Projects → Settings → require tests to pass before deploy. Now the reconciliation guards every change."],
        diff="Same assertions. Looker runs them inside the deploy workflow, so a model change that breaks reconciliation cannot reach production.",
    ),
    12: dict(
        bw="WAD / AO / SAC story", concept="Dashboards, filters, drill",
        superset=["Create the <code>sem.daily_kpis</code> view (solution file), then Big Number with trendline × 3.",
                  "Line chart with 1-year time comparison, Bar by category (cross-filters on), Sunburst, Table + Drill to detail.",
                  "Native filters: fiscal year, region, status (default booked)."],
        lookml=[(M, "always_filter: {")],
        looker=["New dashboard \"Sales Analysis 2025\". Three Single Value tiles (Revenue, Order Count, Avg Order Value) with comparison to last year.",
                "Line: Created Month + Revenue + Revenue Last Year. Bar: Category + Revenue. Table: order lines with drill.",
                "Filters: Created Fiscal Year, Region, Status; turn on cross-filtering.",
                "Stretch: Schedule → PDF to each region manager, filtered by their <code>allowed_region</code>: that is the bursting from roadmap Phase 4."],
        diff="Close for the consumer. Looker dashboards sit on governed measures, can be saved as LookML (code), and schedule with user attributes out of the box.",
    ),
}


LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def md(text):
    """Markdown -> HTML. Python-Markdown needs a blank line before a list; GitHub does not, so add one."""
    out, fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        if (not fence and LIST_ITEM.match(line) and out and out[-1].strip()
                and not LIST_ITEM.match(out[-1]) and not out[-1].startswith((" ", "\t"))):
            out.append("")
        out.append(line)
    return markdown.markdown("\n".join(out), extensions=["tables", "fenced_code"])


def block(text, header, n):
    lines = text.splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(header))
    start = i
    while start > 0 and lines[start - 1].strip().startswith("#"):
        tags = re.findall(r"\bE(\d\d)\b", lines[start - 1])
        if tags and f"{n:02d}" not in tags:      # a comment about another exercise
            break
        start -= 1
    if "{" not in lines[i]:
        return "\n".join(lines[start:i + 1])
    depth, j = 0, i
    while True:
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0:
            break
        j += 1
    ind = len(lines[i]) - len(lines[i].lstrip())
    return "\n".join(l[ind:] if l[:ind].strip() == "" else l for l in lines[start:j + 1])


def build(lab: Path):
    g = lab / "google"
    lk = {p: (g / "lookml" / p).read_text(encoding="utf-8") for p in {f for e in EX.values() for f, _ in e["lookml"]}}
    bq = (g / "sql" / "bigquery_solutions.sql").read_text(encoding="utf-8")
    bq_parts = {int(m.group(1)): m.group(2).strip("\n") for m in
                re.finditer(r"-- ===== E(\d\d)\n(.*?)(?=\n-- ===== E|\Z)", bq, re.S)}
    wb = (lab / "LAB_WORKBOOK.md").read_text(encoding="utf-8")
    secs = {int(m.group(1)): (m.group(2), m.group(3)) for m in
            re.finditer(r"^## Exercise (\d+): (.+?)\n(.*?)(?=^---\s*$|^## )", wb, re.S | re.M)}
    out = []
    for n, e in EX.items():
        title, body = secs[n]
        mins = re.search(r"\(([^)]*min)\)\s*$", title)
        out.append({
            "n": n,
            "id": f"e{n:02d}",
            "title": re.sub(r"\s*\([^)]*min\)\s*$", "", title),
            "time": mins.group(1) if mins else "",
            "bw": e["bw"], "concept": e["concept"], "diff": e["diff"],
            "task_html": md(body.strip()),
            "open": {"sql_id": f"sol-e{n:02d}", "superset": e["superset"]},
            "google": {"lookml": "\n\n".join(block(lk[f], h, n) for f, h in e["lookml"]),
                       "bigquery": bq_parts.get(n, ""), "looker": e["looker"]},
        })
    return out
