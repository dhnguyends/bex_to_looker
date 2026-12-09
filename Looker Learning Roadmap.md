# Chat · Strata · Qwen4-35B-A3B-Compact

- **Model:** `qwen4-35b-a3b-compact`
- **Server:** Strata
- **Date:** 12/8/2026, 11:51:00 PM
- **Messages:** 16
- **Last speed:** 85.6 tokens/s

<!-- local-ai-monitor chat v1 -->

<!-- turn: user -->
### You

You are GCP specialist, give me a roadmap to learn Google Looker  to build report (likewise BEx Query in SAP BW)

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 77.1 tok/s

# Looker Roadmap for an SAP BW / BEx Background

Since you already know BEx Queries, **Info Areas**, and **Characteristics/Key Figures**, you have a huge advantage: Looker is fundamentally the same concept — a **semantic layer** that turns raw tables into business-friendly reporting. The difference is that in Looker you build the semantic layer *in code* (LookML), not in a GUI query builder.

Here is your structured roadmap.

---

## 1. The SAP → Looker Concept Mapping (Read this first)

| SAP BW / BEx Concept | Looker Equivalent |
|---|---|
| **BEx Query** | **Explore** (in LookML) |
| **Info Area / Query Area** | **Model** / Data Source (your database, e.g. BigQuery) |
| **Characteristics** | **Dimensions** (text fields for filtering/grouping) |
| **Key Figures** | **Measures** (numeric fields for aggregation) |
| **Query Elements** (filters, aggregates, paging) | **Explore parameters**: `filters`, `aggregations`, `query` |
| **Info Area Query variants** | Multiple saved **Explores** (or parameterized variants) |
| **Custom Query** | **Looker Studio charts** or custom SQL |
| **BW Semantic Layer / Master Data** | **LookML semantic layer** (one model reused across reports) |
| **Paged/Detail Query** | **Result sets**, drill-down, detail rows |
| **BW Report / Info Area Template** | **Looker Dashboard** (Looker Studio layout) |

**Key takeaway:** A BEx Query is essentially a *defined query* on a semantic layer. In Looker, that definition lives inside `LookML` — an `Explore` is a complete "query" definition (dimensions, measures, filters, joins) that users can query and drill into.

---

## 2. Roadmap Phases

### Phase 0 – Prerequisites (Week 0)
- **SQL** is non-negotiable. If you're coming from SAP, refresh yourself on joins, aggregations, GROUP BY.
- **BigQuery basics**: understand tables, schemas, and that BigQuery is where your data lives (the "Info Area" equivalent).
- **GCP basics**: IAM permissions, projects, billing — you mentioned being a GCP specialist, so this is your strength. Leverage it.
- **Get a Looker account**: sign up for a free Looker sandbox trial (no credit card needed).

### Phase 1 – Looker Platform & Looker Studio (Weeks 1–2)
- Understand the difference between **Looker** (the semantic-layer-driven BI platform) and **Looker Studio** (the free drag-and-drop report builder).
- Connect a data source (BigQuery) to Looker.
- Build your first **Explore** from an existing table.
- Explore **Looker Studio** for quick visualizations, charts, and data blocks.
- **Outcome**: you can produce a dashboard from raw data without any LookML.

### Phase 2 – LookML Deep Dive (Weeks 3–5)
This is the core. You need to get comfortable writing LookML, which is the equivalent of your BEx Query design.
- **Explore**: define fields, dimensions, measures, joins.
- **Derived fields**: calculated key figures equivalent (formulas on measures).
- **Joins**: understand relationships between tables (the BW data model).
- **Filters**: how users filter on characteristics.
- **Constants & parameters**: reusable, parameterized logic.
- **SQL inside LookML**: equivalent to custom queries.
- **Field-level permissions**: controlling access to data.
- **Outcome**: you can build a full LookML model that mirrors a BEx query structure.

### Phase 3 – Replicate a BEx Query in Looker (Weeks 6–7)
Now translate your SAP knowledge directly:
- Pick a classic BEx query (e.g. sales, revenue, or material data).
- Build an **Explore** with:
  - Dimensions (characteristics)
  - Measures (key figures)
  - Filters (query filters)
  - Aggregations (query aggregation)
- Add **query variants**: multiple saved explores or parameterized explores (this is the "Info Area variants" concept).
- Build **drill-down / detail** views to mimic the "detail" query.
- **Outcome**: a complete, reusable "query" definition in LookML.

### Phase 4 – Visualization & Reporting (Weeks 8–9)
- **Looker Dashboards**: build layouts mirroring SAP report templates.
- **Looker Studio**: for flexible, custom charts (the "custom query" equivalent).
- **Data blocks**: reuse LookML data in multiple dashboards.
- **Scheduled emails / alerts**: automate distribution (equivalent to scheduled BW reports).
- **Embedding**: embed Looker reports in other tools (like SAP portals).
- **Outcome**: a complete report layout with automated distribution.

### Phase 5 – Advanced / Governance (Weeks 10–12)
- **Performance**: optimize queries, materialization, DBX.
- **Permissions / Roles**: control access to data (equivalent to SAP authorization).
- **API / SDK**: integrate Looker with your GCP data pipelines.
- **Migration from SAP BW**: understand how to move BW data models into BigQuery + LookML.
- **Outcome**: a governed, secure, performant Looker deployment.

---

## 3. Recommended Resources

- **Looker Academy** (free): structured courses/paths for *Analysts*, *Developers*, and *Admins*. These are the closest to formal "certification."
- **Google Cloud Skills Boost**: labs on BigQuery and data analytics.
- **Looker Documentation**: the `LookML` reference is essential reading.
- **Looker Blog / Community**: real-world modeling patterns.
- **BigQuery Public Datasets**: for hands-on practice with real data.

---

## 4. Capstone Project (Recommended)

Build a complete **BEx-to-Looker** translation:
1. Take one SAP BEx query (e.g. "Revenue by Product" with characteristics: Region, Product, Time).
2. Load the underlying data into BigQuery.
3. Create a **LookML model** with dimensions, measures, and derived fields.
4. Build an **Explore** with filters and aggregations.
5. Build a **Looker Dashboard** with a layout mirroring the SAP report.
6. Add scheduled emails/alerts.
7. Document the mapping: "BEx characteristic → Looker dimension," etc.

**Outcome:** a portfolio-ready project that proves you can rebuild SAP BW reports in Google Looker.

---

## 5. Certification / Next Steps

- **No formal Google certification exists for Looker** (unlike BigQuery). Looker Academy provides *completion badges* for its paths.
- **For formal credentials**: consider **Google Cloud "Data Analytics"** or **"BigQuery"** certifications, since your GCP expertise is the bridge.
- **Next step**: once you've built the capstone, you can pursue **SAP → BigQuery migration** consulting, which is a high-demand niche.

---

**Summary:** Your SAP BW experience gives you a *huge* head start on Looker's semantic layer. The gap to fill is **SQL + LookML + BigQuery + GCP integration**. Follow the roadmap, and you'll translate BEx queries into Looker reports efficiently.

Let me know if you'd like a detailed week-by-week schedule, or specific sample LookML snippets to get you started.

<!-- turn: user -->
### You

Further expand and elaborate Phase 0 – Prerequisites into action items

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 79.3 tok/s

# Phase 0 — Prerequisites: Expanded Action Plan

Think of this as **the "Info Area setup" phase**. In SAP BW, before you can write a BEx Query, you must have a working Info Area, a defined semantic layer, and an authorized environment. Phase 0 is the Looker equivalent: **build the working environment before writing LookML.**

Split it into 7 workstreams, each with checkboxes, deliverables, and a final readiness gate.

---

## Workstream A — SQL Refresher (The "Query Language" of the Semantic Layer)

In SAP BW, you never wrote raw SQL — you wrote queries against an Info Area, and the BW engine generated SQL internally. **In Looker, you must understand SQL**, because LookML ultimately compiles into SQL.

### Action Items

1. **Re-read the core SQL constructs**, mapping them to BEx concepts:
   - `SELECT` → equivalent to "Info Area query" (the base query).
   - `GROUP BY` → equivalent to "characteristic grouping."
   - `JOIN` → equivalent to "Info Area joins" (connecting multiple tables in one query).
   - `FILTER` / `WHERE` → equivalent to BEx filter conditions.
   - `AGGgregation` → equivalent to BEx aggregate functions (SUM, AVG, COUNT).

2. **Do hands-on SQL exercises** using a **sample dataset** in BigQuery (see Workstream D for the dataset definition).
   - Write a query that aggregates `revenue` by `region`.
   - Write a query with `JOIN` between a fact table and dimension tables.
   - Write a query that filters on a characteristic and groups by a second characteristic.

3. **Verify** you can read the SQL generated by Looker (this is a critical skill — Looker shows you the SQL it generates when you preview an Explore).

### Deliverable
- ✅ 3 SQL queries written from scratch on the sample dataset (aggregation, join, filter).
- ✅ Can read the SQL output of a Looker Explore.

---

## Workstream B — BigQuery (The "Info Area" Equivalent)

In SAP, the Info Area holds the data. In Looker, your **data source** (BigQuery) plays that role. You must treat BigQuery as your "warehouse," not just a database.

### Action Items

1. **Understand BigQuery's architecture:**
   - Columnar storage, slots, `slots` (parallel processing units).
   - Partitioning vs. unpartitioned tables.
   - `UNDO`, `slots`, and `slot time` — cost concepts (you're a GCP specialist, so this is likely familiar).

2. **Understand the "semantic layer" connection:**
   - BigQuery is the raw data. Looker sits on top, building a semantic layer.
   - Looker connects to BigQuery through a **connector** (native connector is standard).
   - BigQuery data models can be "joined" in Looker (like BW Info Areas with multiple tables).

3. **Learn BigQuery-specific SQL differences:**
   - `SELECT` in BigQuery uses columnar-style syntax.
   - Materialization (the equivalent of "BW materialization" — caching query results).
   - `UNDO` and slot management.

4. **Set up a small test dataset:**
   - Load a fact table (e.g., `sales_fact`) and two dimension tables (`product_dim`, `region_dim`).
   - This is your "mini Info Area" for practice.

### Deliverable
- ✅ A working BigQuery project with 3 tables loaded.
- ✅ Can run queries in BigQuery and understand the output.
- ✅ Knows how BigQuery connects to Looker.

---

## Workstream C — GCP Environment Setup (IAM, Billing, Project)

Since you're a **GCP specialist**, you likely already know this — but you must set up the **specific permissions** that a Looker workflow requires.

### Action Items

1. **Create a dedicated GCP project** for your Looker learning (separate from production).

2. **Configure IAM roles:**
   - `roles/looker.admin` — for admin access to the Looker instance.
   - `roles/looker.developer` — for developer access (this is the equivalent of "Info Area admin").
   - `roles/bigquery.user` — for querying BigQuery.
   - `roles/bigquery.dataEditor` — for editing data models.

3. **Configure billing/monitoring:**
   - Understand Looker licensing vs. BigQuery billing.
   - Track slot usage for cost awareness (this is a "BEx BW" cost concept).

4. **Verify the instance setup:**
   - Confirm you have a working **Looker Developer** account (free sandbox / trial).
   - Confirm you have a **BigQuery data source** connected.

### Deliverable
- ✅ IAM roles set for Looker admin + developer.
- ✅ BigQuery data source connected.
- ✅ A working sandbox/trial instance for practice.

---

## Workstream D — Prepare a "BEx-Like" Dataset

You need a sample dataset that mimics a **classic BEx query scenario** so you can practice the mapping in Phase 0.

### Action Items

1. **Design a mini "BEx-like" dataset:**

   **Fact table (`sales_fact`):**
   ```
   region   (dimension)
   product  (dimension)
   revenue  (measure / key figure)
   date     (time characteristic)
   ```

   **Dimension tables:**
   ```
   product_dim  (product_id, product_name, category)
   region_dim   (region_id, region_name, country)
   ```

2. **Load the dataset into BigQuery** using SQL.

3. **Map the BEx concepts:**
   - `region` = BEx characteristic → Looker dimension.
   - `revenue` = BEx key figure → Looker measure.
   - `date` = BEx time characteristic → Looker dimension.

4. **Run a BEx-style query in SQL:**
   ```sql
   SELECT region, SUM(revenue) AS total_revenue
   FROM sales_fact
   GROUP BY region
   ```
   This is the SQL that will become your first **Explore**.

### Deliverable
- ✅ 3 tables loaded in BigQuery (fact + 2 dimensions).
- ✅ One BEx-style SQL query written.
- ✅ Understanding that each column maps to a LookML concept.

---

## Workstream E — Tooling & Working Environment

This is the **"SAP front-end vs. front-end"** equivalent. In SAP, you use the BEx GUI. In Looker, you use LookML code.

### Action Items

1. **Set up your development environment:**
   - Install a code editor / IDE for writing LookML (e.g. VS Code, or the Looker web IDE).
   - Set up a **Git repository** for versioning your LookML models (equivalent to BW "version management").

2. **Understand the Looker instance types:**
   - **Looker Developer** instance (for sandbox/learning).
   - **Production instance** (for real deployment).

3. **Learn the LookML file structure:**
   - `.model` files → equivalent to BEx "query files."
   - `field` declarations → dimensions and measures.
   - `Explore` declarations → query definitions.

4. **Understand versioning:**
   - `git` → version control for your LookML.
   - "Model versioning" → equivalent to BW versioning.

### Deliverable
- ✅ Git repo set up.
- ✅ Working IDE for LookML.
- ✅ Understanding of model file structure.

---

## Workstream F — Glossary & Documentation (SAP → Looker Mapping)

Create your own **mapping glossary** — this becomes your cheat sheet for Phase 2–5.

### Action Items

1. **Build the mapping table** (already in the previous answer):
   - BEx Query → Explore.
   - Info Area → Model/Data Source.
   - Characteristics → Dimensions.
   - Key Figures → Measures.
   - Custom Query → Looker Studio.

2. **Write your own glossary**, using your BEx terminology:
   - "BEx characteristic" → "Looker dimension" (with your own wording).
   - "BEx key figure" → "Looker measure."
   - "BEx Info Area" → "BigQuery data source."

3. **Document the differences:**
   - SQL is a **language** in Looker; a **query** is a **definition** in SAP.
   - Looker's semantic layer is **reusable** (like a BW semantic layer).

### Deliverable
- ✅ A mapping glossary you can reference later.
- ✅ A list of differences between SAP BW and Looker.

---

## Workstream G — Soft Skills / Collaboration (The "SAP BW User" Equivalent)

In SAP, you work with a **BW user** (an analyst who runs queries). In Looker, you work with **users/analysts** who run reports.

### Action Items

1. **Understand the audience:**
   - In SAP, BEx queries are used by **analysts** (business users).
   - In Looker, reports/dashboards are used by **analysts** too.
   - Your job: translate a BEx query into a Looker report for these users.

2. **Understand permissions:**
   - In SAP, authorization is a key concept.
   - In Looker, permissions control access to data models.

3. **Understand distribution:**
   - In SAP, reports are **scheduled/distributed** (equivalent to scheduled BW reports).
   - In Looker, reports can be **scheduled, emailed, or embedded** (equivalent to BW distribution).

### Deliverable
- ✅ Understanding of user roles.
- ✅ Understanding of permissions/authorization.

---

## Phase 0 Readiness Gate (Final Test)

Before moving to Phase 1, confirm you have completed all of the above. Run these 3 self-tests:

### Test 1 — SQL
- ✅ Write a query on the sample dataset that aggregates `revenue` by `region` and filters on `date`.
- ✅ Verify the output.

### Test 2 — BigQuery
- ✅ Load the 3 tables.
- ✅ Run a BEx-style query.
- ✅ Understand the output.

### Test 3 — Looker
- ✅ Working Looker sandbox.
- ✅ Connected BigQuery data source.
- ✅ IAM roles set for admin + developer.

---

## Recommended Timeline (2 Weeks / 10 Days)

| Day | Focus |
|---|---|
| Days 1–2 | SQL refresher + BigQuery architecture (Workstreams A, B) |
| Days 3–4 | GCP environment setup + IAM roles (Workstream C) |
| Days 5–6 | Prepare the "BEx-like" dataset (Workstream D) |
| Days 7–8 | Tooling + Git repo setup (Workstream E) |
| Days 9–10 | Glossary documentation + readiness gate (Workstreams F, G) |

---

## Summary

Phase 0 is not just "reading." It is **hands-on setup**: you must have a **working BigQuery project**, a **working Looker instance**, and a **ready-to-translate dataset**. The gate test confirms you're ready for Phase 1.

If you want, I can give you a **detailed SQL script** for the dataset (Workstream D), a **sample LookML model file** for Phase 0 practice, or a **step-by-step IAM setup** checklist.

<!-- turn: user -->
### You

Further expand and elaborate the Phase 1 – Looker Platform & Looker Studio (Weeks 1–2) into action items

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 87.2 tok/s

# Phase 1 — Looker Platform & Looker Studio: Expanded Action Plan

Phase 1 is the **"front-end orientation" phase** — the equivalent of learning the BEx GUI and Info Area in SAP. Before writing any LookML, you need to understand how *reports are consumed* and how *data is connected* in both the Looker platform and Looker Studio.

Split into 8 workstreams, with checkboxes, deliverables, and a final readiness gate.

---

## Important Correction (Read This First)

In my previous Phase 0 answer, I listed IAM roles like `roles/looker.admin` and `roles/looker.developer`. **These roles do not exist in Google Cloud.** Looker licensing is **not IAM-based** — it is handled through a Google Cloud/Enterprise agreement or a reseller contract.

Here is the accurate setup:

| What you need | How to get it |
|---|---|
| **Looker Studio** | Free, included with a Google Workspace account or a personal Google account. No GCP IAM role needed. |
| **Looker Platform** | Requires an Enterprise/reseller agreement with Google Cloud. Access is via a **Looker license**, not IAM roles. |
| **BigQuery data access** | `roles/bigquery.dataEditor` + `roles/bigquery.jobUser` (these are real GCP IAM roles). |
| **BigQuery cost management** | Not IAM-based — billed through GCP slot/byte pricing. |

So your Phase 0 IAM setup should focus on:
- `roles/bigquery.dataEditor` — to write/edit data.
- `roles/bigquery.jobUser` — to run queries.
- **Not** `roles/looker.admin` or `roles/looker.developer` (these don't exist).

---

## Workstream 1 — Platform Orientation: Looker vs Looker Studio (Days 1–2)

The first thing to grasp is that **Looker Studio** and **Looker (the platform)** are different products serving different purposes.

### Action Items

1. **Understand the two products:**
   - **Looker Studio** = free, drag-and-drop report builder, built on raw data (no semantic layer). This is the closest equivalent to a **"custom query"** in SAP.
   - **Looker platform** = semantic-layer-driven BI platform, built on LookML models. This is the closest equivalent to a **"BEx Query"** — a defined query on a semantic layer.

2. **Understand the data flow:**
   ```
   Raw data (BigQuery) → LookML model (semantic layer) → Looker Explore → Report/Dashboard
   ```
   vs.
   ```
   Raw data (BigQuery) → Looker Studio chart → Report/Dashboard
   ```

3. **Understand the audience difference:**
   - **Looker platform**: for business analysts who run standardized queries (equivalent to BEx Query).
   - **Looker Studio**: for ad-hoc, flexible, custom charts (equivalent to custom query).

4. **Understand distribution:**
   - **Looker platform**: scheduled emails, alerts, embed, API.
   - **Looker Studio**: scheduled emails, alerts, embed.

### Deliverable
- ✅ Can explain the difference between Looker Studio and Looker platform.
- ✅ Understand the data flow: raw data → semantic layer → explore → dashboard.
- ✅ Understand the audience/distribution difference.

---

## Workstream 2 — Looker Studio Setup & BigQuery Connection (Days 3–4)

This is the **"connecting the Info Area"** equivalent. You must connect a data source to looker studio.

### Action Items

1. **Create a Google account** (personal or Workspace) and set up **Looker Studio**.
   - Go to `lookerstudio.google.com`.
   - Sign in with a Google account.
   - Create a new report or dashboard.

2. **Connect BigQuery as a data source:**
   - In Looker Studio, go to **Data Source** → **BigQuery**.
   - Select your **project**, **dataset**, and **table**.
   - Verify the connection works.

3. **Understand the data source connection types:**
   - **BigQuery** (native connector) — the "Info Area" equivalent.
   - **Google Sheets**, **CSV**, **GA** — other common sources (these are not GCP-specific).
   - **Add a table** (custom query equivalent) — lets you define a query directly in the GUI.

4. **Understand the "add a table" concept:**
   - In Looker Studio, you can define a query **directly in the GUI** (equivalent to a custom query in SAP).
   - This lets you add fields, aggregations, and filters without LookML.

### Deliverable
- ✅ Working Looker Studio account.
- ✅ BigQuery connected as a data source.
- ✅ Can add a table/query in the GUI.

---

## Workstream 3 — Looker Studio Report Building (Days 5–6)

This is the **"BEx report template"** equivalent — building layouts and charts.

### Action Items

1. **Build a first report/dashboard:**
   - Add a **chart** (e.g., a bar chart of `revenue` by `region`).
   - Add a **table** (e.g., a detail table of `revenue` by `product`).
   - Add a **text/label** block.

2. **Understand chart types:**
   - Bar, line, pie, area, gauge, scorecard, table, map.
   - Understand which chart type fits each data shape.

3. **Understand controls:**
   - **Date range control** — filters on time characteristics (equivalent to BEx "time filter").
   - **Filter control** — filters on characteristics (equivalent to BEx filter).
   - **Selector control** — picks a dimension (equivalent to BEx characteristic selection).
   - **Page/tab layout** — multiple tabs/pages (equivalent to multiple Info Areas).

4. **Understand data blocks:**
   - **Data blocks** — reuse a data block across multiple pages/tabs (equivalent to reusing an Info Area).
   - **Reusable charts** — the "custom query" equivalent.

5. **Understand field aggregation:**
   - SUM, AVG, COUNT, COUNTA, MIN, MAX — equivalent to BEx aggregate functions.

### Deliverable
- ✅ A working Looker Studio report with:
  - At least 1 bar chart (revenue by region).
  - At least 1 table (revenue detail by product).
  - At least 1 date range control.
  - At least 1 filter control.
- ✅ Understands chart types and controls.
- ✅ Understands data blocks and reusable charts.

---

## Workstream 4 — Looker Platform Navigation & Explore Interface (Days 7–8)

This is the **"BEx GUI"** equivalent — the query builder interface in the Looker platform.

### Action Items

1. **Get access to the Looker platform:**
   - If you have a **license**, set up a **Looker instance** (via Google Cloud/Enterprise agreement or reseller).
   - If you don't, use the **Looker sandbox** or **trial instance** (available via Google Cloud or a Looker trial).
   - Navigate the platform: Explore interface, preview, save.

2. **Understand the Explore interface:**
   - **Field selection** — select dimensions and measures (equivalent to BEx characteristics/key figures).
   - **Filter UI** — add filters (equivalent to BEx filter).
   - **Preview SQL** — see the SQL generated (equivalent to BEx query SQL).
   - **Save/query variants** — multiple saved explores (equivalent to BEx query variants).

3. **Understand drill-down:**
   - **Click on a chart** to drill into detail (equivalent to BEx detail query).
   - **Preview SQL** to see the detail query.

4. **Understand the difference between "raw table" and "LookML model":**
   - **Raw table** (equivalent to a custom query) — direct query on raw data.
   - **LookML model** (equivalent to a semantic layer/Info Area) — a defined query structure.

### Deliverable
- ✅ Working Looker platform instance (sandbox/trial/license).
- ✅ Can navigate the Explore interface.
- ✅ Can select fields, add filters, preview SQL.
- ✅ Can build drill-down/detail views.

---

## Workstream 5 — First "Raw Data" Explore (Days 9–10)

This is the **"first BEx query"** equivalent — building a query directly from raw data, with no LookML.

### Action Items

1. **Pick a simple dataset:**
   - Use the `sales_fact` dataset (from Phase 0 Workstream D).
   - Columns: `region`, `product`, `revenue`, `date`.

2. **Build a query in the GUI:**
   - In Looker Studio or Looker platform:
     - Select fields: `region`, `product`, `revenue`, `date`.
     - Add aggregation: `SUM(revenue)`.
     - Add filters: `region`, `date`.
     - Add grouping: `region`.
   - Preview the SQL.

3. **Verify the output:**
   - Run the query.
   - Check the output.
   - Verify the SQL matches what you expect.

### Deliverable
- ✅ A working raw-data query/Explore.
- ✅ SQL output matches the BEx-style query.
- ✅ Can explain the mapping: `region` = characteristic, `revenue` = key figure.

---

## Workstream 6 — Sharing, Distribution & Automation (Days 11–12)

This is the **"scheduled BW report"** equivalent.

### Action Items

1. **Understand distribution options:**
   - **Scheduled emails** — scheduled distribution (equivalent to scheduled BW reports).
   - **Alerts** — automated alerts (equivalent to BW automated alerts).
   - **Embed** — embedding in other tools (equivalent to embedding in SAP portals).
   - **API/SDK** — integration with data pipelines (equivalent to BW integration).

2. **Set up a scheduled email:**
   - Go to Looker Studio or Looker platform.
   - Set up a **scheduled email** for the report.
   - Configure frequency (daily/weekly/monthly).

3. **Set up an alert:**
   - Set up an **alert** for a threshold or condition.
   - Configure alert recipients.

4. **Understand embedding:**
   - Embed the report in another tool (equivalent to embedding in SAP portals).
   - Understand the API/SDK options.

### Deliverable
- ✅ A scheduled email set up.
- ✅ An alert set up.
- ✅ Understands embedding/API options.

---

## Workstream 7 — Glossary / Mapping Notes (Days 13–14)

Continue building your mapping glossary (from Phase 0).

### Action Items

1. **Extend the mapping table:**
   - BEx Query → Explore.
   - Info Area → Model/Data Source.
   - Characteristics → Dimensions.
   - Key Figures → Measures.
   - Custom Query → Looker Studio chart.

2. **Write your own glossary** (using your BEx terminology):
   - "BEx characteristic" → "Looker dimension."
   - "BEx key figure" → "Looker measure."
   - "BEx Info Area" → "BigQuery data source."

3. **Document the differences:**
   - SQL is a **language** in Looker; a **query** is a **definition** in SAP.
   - Looker's semantic layer is **reusable** (like a BW semantic layer).
   - Looker Studio is **ad-hoc**; Looker platform is **standardized**.

### Deliverable
- ✅ A mapping glossary you can reference later.
- ✅ A list of differences between SAP BW and Looker.

---

## Workstream 8 — Collaboration / Soft Skills (Days 15–16)

This is the **"SAP BW user"** equivalent.

### Action Items

1. **Understand the audience:**
   - In SAP, BEx queries are used by **analysts** (business users).
   - In Looker, reports/dashboards are used by **analysts** too.
   - Your job: translate a BEx query into a Looker report for these users.

2. **Understand permissions:**
   - In SAP, authorization is a key concept.
   - In Looker, permissions control access to data models.

3. **Understand distribution:**
   - In SAP, reports are **scheduled/distributed** (equivalent to scheduled BW reports).
   - In Looker, reports can be **scheduled, emailed, or embedded** (equivalent to BW distribution).

### Deliverable
- ✅ Understanding of user roles.
- ✅ Understanding of permissions/authorization.

---

## Phase 1 Readiness Gate (Final Test)

Before moving to Phase 2, confirm you have completed all of the above. Run these 3 self-tests:

### Test 1 — Looker Studio
- ✅ Working Looker Studio account.
- ✅ BigQuery connected.
- ✅ Can add a table/query in the GUI.
- ✅ Can build a report with charts, controls, and data blocks.

### Test 2 — Looker Platform
- ✅ Working Looker platform instance (sandbox/trial/license).
- ✅ Can navigate the Explore interface.
- ✅ Can select fields, add filters, preview SQL.
- ✅ Can build drill-down/detail views.

### Test 3 — Distribution
- ✅ Scheduled email set up.
- ✅ Alert set up.
- ✅ Understands embedding/API options.

---

## Recommended Timeline (2 Weeks / 14 Days)

| Day | Focus |
|---|---|
| Days 1–2 | Platform orientation (Workstream 1) |
| Days 3–4 | Looker Studio setup + BigQuery connection (Workstream 2) |
| Days 5–6 | Looker Studio report building (Workstream 3) |
| Days 7–8 | Looker platform navigation + Explore interface (Workstream 4) |
| Days 9–10 | First "raw data" Explore (Workstream 5) |
| Days 11–12 | Sharing, distribution & automation (Workstream 6) |
| Days 13–14 | Glossary documentation + collaboration (Workstreams 7, 8) |

---

## Summary

Phase 1 is not just "reading." It is **hands-on setup**: you must have a **working Looker Studio report**, a **working Looker platform instance**, and a **ready-to-translate dataset**. The gate test confirms you're ready for Phase 2.

If you want, I can give you a **detailed SQL script** for the dataset (Phase 0 Workstream D), a **sample LookML model file** for Phase 0 practice, or a **step-by-step IAM setup** checklist.

<!-- turn: user -->
### You

Further expand and elaborate the Phase 2 – LookML Deep Dive (Weeks 3–5) into action items

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 88 tok/s

# Phase 2 — LookML Deep Dive: Expanded Action Plan

Phase 2 is the **"semantic layer build" phase** — the direct equivalent of designing an Info Area / BEx Query structure in SAP BW. In this phase, you move from the GUI of Phase 1 into **LookML code**, and you build a reusable semantic layer that can serve multiple reports.

**Key analogy:**
| SAP Concept | Looker Equivalent |
|---|---|
| Info Area (data model design) | **Model + View** structure in LookML |
| Characteristic | **Dimension field** |
| Key Figure | **Measure field** |
| BEx Query (the query definition) | **Explore** |
| BEx Query Parameter / Info Area Variant | **Looker Parameter / Query Parameter** |
| BW Aggregate Table / Materialized View | **Persistent Derived Table** |
| BEx Formula / Condition | **Derived measure / SQL table calculation** |
| BEx "Restriction" (filter) | **Explore filter / SQL `WHERE` clause** |
| BEx Custom Query | **SQL inside LookML** (native SQL + SQL in fields) |
| BW Version Control | **Git / Looker deployment workflow** |

---

## Workstream 1 — LookML Project Architecture & File Structure (Days 1–3)

This is the **"file structure" phase** — the equivalent of an Info Area file structure in SAP. You need to understand how Looker organizes models.

### Action Items

1. **Understand the file hierarchy:**
   ```
   project/
     ├── sales.model (or .lkml)
     ├── sales.view (or .lkml)
     └── fields/  (or .lkml)
   ```
   In Looker, every `.lkml` file is a **model file** that contains:
   - `connection` declarations
   - `model` declarations
   - `view` declarations
   - `field` declarations
   - `explore` declarations

2. **Understand the core objects:**
   - **Model**: the top-level container (equivalent to "Info Area").
   - **View**: a table + its fields (equivalent to "BEx Query").
   - **Explore**: a query definition on a view (equivalent to "BEx Query").

3. **Understand the naming conventions:**
   - `.lkml` files are the model files (but you can also use `.model`).
   - The `view` name maps to the table name.
   - The `explore` name maps to the query definition.

4. **Build a simple project:**
   - Create a Looker project in **Looker Developer** (the sandbox) — this is free and is the closest equivalent to a "Learning/Dev Instance."
   - Create a `sales.model` file.
   - Create a `sales.view` file.
   - Create a `sales.explore` file.

5. **Verify the structure:**
   - Open the project in the Looker Developer sandbox.
   - Confirm that the model, view, and explore files are visible.

### Deliverable
- ✅ Working Looker Developer project with 3 files.
- ✅ Understand the hierarchy: model → view → explore.
- ✅ Understand naming conventions.

---

## Workstream 2 — Views, Explores, and Fields (The Core Objects) (Days 4–5)

This is the **"Query definition" phase** — the equivalent of writing a BEx Query.

### Action Items

1. **Define a View:**
   ```
   view: sales_fact {
     table_name: sales_fact
     ...
   }
   ```
   The `view` maps to a table in BigQuery (equivalent to a "BEx Query" against a table).

2. **Define an Explore:**
   ```
   explore: sales_fact {
     ...
   }
   ```
   The `explore` is a **query definition** on the view.

3. **Define Fields:**
   - **Dimensions** (`dimension:` declarations) → characteristics.
   - **Measures** (`measure:` declarations) → key figures.
   - **Derived measures** (`derived:` declarations) → formulas.

4. **Understand the "Field" concept:**
   - `dimension:` → characteristics (BEx characteristic equivalent).
   - `measure:` → key figures (BEx key figure equivalent).
   - `derived:` → formulas (BEx formula equivalent).

5. **Build a minimal model:**
   ```
   model: sales {
     view: sales_fact {
       table_name: sales_fact
       dimension: region {
         sql: ${table.region} ;;
       }
       measure: total_revenue {
         type: sum
         sql: ${revenue} ;;
       }
     }
   }
   ```
   (Replace `${...}` with your actual table/column names.)

### Deliverable
- ✅ Working view + explore + fields.
- ✅ Can define dimensions and measures.
- ✅ Understand the mapping: dimension = characteristic, measure = key figure.

---

## Workstream 3 — Field Types & Data Types (Days 6–7)

This is the **"data type" phase** — the equivalent of SAP data type mapping (characteristics vs. key figures).

### Action Items

1. **Understand the data types:**
   - `string` → characteristic equivalent.
   - `float` → key figure equivalent.
   - `integer` → key figure equivalent.
   - `timestamp` → time characteristic equivalent.
   - `boolean` → Boolean characteristic equivalent.

2. **Understand field type mapping:**
   - `dimension` → characteristics.
   - `measure` → key figures.
   - `derived` → formulas.

3. **Understand field-level mapping:**
   - A `dimension` maps to a characteristic (but in Looker, it maps to the column type).
   - A `measure` maps to a key figure (but in Looker, it maps to the aggregation type).

4. **Build a model with multiple field types:**
   - `dimension: region` (string)
   - `measure: total_revenue` (float)
   - `derived: avg_order` (formula)

### Deliverable
- ✅ Working model with multiple field types.
- ✅ Understand the mapping: string = characteristic, float = key figure.

---

## Workstream 4 — Measures, Aggregations, and Aggregation Types (Days 8–9)

This is the **"aggregation" phase** — the equivalent of BEx aggregation types (SUM, AVG, COUNT).

### Action Items

1. **Understand aggregation types:**
   - `sum` → equivalent to BEx SUM aggregation.
   - `average` → equivalent to BEx AVG aggregation.
   - `count` → equivalent to BEx COUNT aggregation.
   - `count_distinct` → equivalent to BEx COUNT DISTINCT.

2. **Understand the "aggregation" concept:**
   - In Looker, `aggregation:` declarations define how measures are aggregated.
   - In BEx, `aggregation:` declarations define how key figures are aggregated.

3. **Understand aggregation differences:**
   - BEx aggregates by characteristic groups.
   - Looker aggregates by field (equivalent to BEx aggregation).

4. **Build a model with aggregation types:**
   ```
   measure: total_revenue {
     type: sum
     sql: ${revenue} ;;
   }
   measure: avg_order {
     type: average
     sql: ${revenue} ;;
   }
   ```

### Deliverable
- ✅ Working model with aggregation types.
- ✅ Understand the mapping: sum = SUM aggregation, average = AVG.

---

## Workstream 5 — Joins (The Info Area Join Equivalent) (Days 10–11)

This is the **"Info Area join" phase** — the equivalent of connecting multiple tables in a BW Info Area.

### Action Items

1. **Understand join types:**
   - `many_to_one` → equivalent to BW Info Area join (one table connects to another).
   - `one_to_one` → equivalent to BW "one-to-one" join.
   - `one_to_many` → equivalent to BW "one-to-many" join.

2. **Understand the join relationship:**
   - In Looker, `join:` declarations define how tables relate.
   - In BEx, `join:` declarations define how tables relate.

3. **Understand join differences:**
   - BEx joins via Info Area relationships.
   - Looker joins via `relationship:` declarations.

4. **Build a model with joins:**
   ```
   view: sales_fact {
     table_name: sales_fact
     join: product_dim {
       type: many_to_one
       relationship: many_to_one
       sql: ON sales_fact.product_id = product_dim.product_id ;;
     }
   }
   ```

### Deliverable
- ✅ Working model with joins.
- ✅ Understand the mapping: join = Info Area join, relationship = one-to-one.

---

## Workstream 6 — Derived Measures, Formulas, and SQL Table Calculations (Days 12–13)

This is the **"formula" phase** — the equivalent of BEx formulas and conditions.

### Action Items

1. **Understand derived measures:**
   - `derived:` declarations → formulas (equivalent to BEx formula).

2. **Understand derived measures differences:**
   - BEx formulas are derived from characteristics.
   - Looker derived measures are derived from columns.

3. **Understand SQL table calculations:**
   - `SQL table calcs:` → equivalent to BEx condition/formula.
   - In BEx, condition/formula is defined in the query.
   - In Looker, SQL table calcs are defined in the `derived:` declaration.

4. **Build a model with derived measures:**
   ```
   measure: avg_order {
     type: average
     sql: ${revenue} / ${orders} ;;
   }
   measure: yoy_growth {
     sql: (SUM(${revenue}) - ${last_year}) / ${last_year} ;;
   }
   ```

### Deliverable
- ✅ Working model with derived measures.
- ✅ Understand the mapping: derived = formula, SQL table calcs = condition.

---

## Workstream 7 — Derived Tables & Persistent Derived Tables (Days 14–15)

This is the **"aggregate table" phase** — the equivalent of BW aggregate tables / materialized views.

### Action Items

1. **Understand derived tables:**
   - `derived_table:` → equivalent to BW aggregate table.
   - In Looker, derived tables are defined in the `derived:` declaration.

2. **Understand persistent derived tables:**
   - `persistent:` → equivalent to BW materialized view.
   - In BEx, a persistent derived table is a "aggregate" table.

3. **Understand persistent derived tables differences:**
   - BEx aggregate tables are materialized.
   - Looker persistent derived tables are cached.

4. **Build a model with derived tables:**
   ```
   derived_table: {
     sql: SELECT region, SUM(revenue) AS total FROM sales_fact ;;
   }
   ```

### Deliverable
- ✅ Working derived table / persistent derived table.
- ✅ Understand the mapping: derived = aggregate table, persistent = materialized.

---

## Workstream 8 — SQL Inside LookML (Native SQL vs. SQL in Fields) (Days 16–17)

This is the **"custom query" phase** — the equivalent of BEx custom queries.

### Action Items

1. **Understand native SQL:**
   - `native_sql:` → equivalent to BEx custom query.
   - In Looker, native SQL is defined in the `sql:` declaration.

2. **Understand SQL in fields:**
   - `sql:` → equivalent to BEx custom query.

3. **Understand SQL differences:**
   - BEx custom queries are defined in the query.
   - Looker custom SQL is defined in the `sql:` declaration.

4. **Build a model with SQL inside LookML:**
   ```
   measure: custom_query {
     sql: SELECT region, SUM(revenue) FROM sales_fact ;;
   }
   ```

### Deliverable
- ✅ Working model with SQL inside LookML.
- ✅ Understand the mapping: native SQL = custom query, SQL in fields = custom query.

---

## Workstream 9 — Parameters, Query Parameters, and Query Variants (Days 18–19)

This is the **"query variant" phase** — the equivalent of BEx query variants / Info Area variants.

### Action Items

1. **Understand parameters:**
   - `parameter:` → equivalent to BEx query parameter.
   - In Looker, parameters define query variants.

2. **Understand query parameters:**
   - `query_parameter:` → equivalent to BEx query parameter.

3. **Understand query parameter differences:**
   - BEx query parameters are defined in the query.
   - Looker query parameters are defined in the `parameter:` declaration.

4. **Build a model with parameters:**
   ```
   parameter: date_filter {
     type: date
   }
   ```

5. **Build query variants:**
   ```
   explore: sales_fact {
     query_parameter: date_filter {
       type: date
     }
   }
   ```

### Deliverable
- ✅ Working model with parameters.
- ✅ Can build query variants.
- ✅ Understand the mapping: parameter = query parameter, query variant = Info Area variant.

---

## Workstream 10 — Constants, Named Groups, and Reusable Logic (Days 20–21)

This is the **"reusable logic" phase** — the equivalent of reusable Info Area logic in SAP.

### Action Items

1. **Understand constants:**
   - `constant:` → equivalent to reusable logic.
   - In Looker, constants are defined in `constant:` declarations.

2. **Understand named groups:**
   - `group:` → equivalent to reusable logic.

3. **Understand reusable logic differences:**
   - BEx reusable logic is defined in the Info Area.
   - Looker reusable logic is defined in `constant:` declarations.

4. **Build a model with constants and named groups:**
   ```
   constant: fiscal_year {
     value: "2025"
   }
   ```

### Deliverable
- ✅ Working model with constants.
- ✅ Understand the mapping: constant = reusable logic, group = reusable logic.

---

## Workstream 11 — Filters, Restrictions, and SQL WHERE Clauses (Days 22–23)

This is the **"filter" phase** — the equivalent of BEx restrictions (filters).

### Action Items

1. **Understand filters:**
   - `filter:` → equivalent to BEx restriction.

2. **Understand SQL WHERE clauses:**
   - `WHERE:` → equivalent to BEx restriction.

3. **Understand filter differences:**
   - BEx restrictions are defined in the query.
   - Looker filters are defined in `filter:` declarations.

4. **Build a model with filters:**
   ```
   explore: sales_fact {
     filter: region {
       sql: WHERE region = 'EMEA' ;;
     }
   }
   ```

### Deliverable
- ✅ Working model with filters.
- ✅ Understand the mapping: filter = restriction, WHERE = restriction.

---

## Workstream 12 — Labels, Descriptions, and Metadata (Days 24–25)

This is the **"metadata" phase** — the equivalent of BW metadata/annotations.

### Action Items

1. **Understand field metadata:**
   - `label:` → equivalent to BW metadata.
   - `description:` → equivalent to BW metadata.

2. **Understand metadata differences:**
   - BEx metadata is defined in the query.
   - Looker metadata is defined in `label:` declarations.

3. **Build a model with metadata:**
   ```
   dimension: region {
     label: "Region"
     description: "The region of the sale"
   }
   ```

### Deliverable
- ✅ Working model with metadata.
- ✅ Understand the mapping: label = metadata, description = metadata.

---

## Workstream 13 — Testing, Validation, Preview SQL, Dev vs Production (Days 26–27)

This is the **"testing" phase** — the equivalent of testing a BEx query in SAP.

### Action Items

1. **Understand preview SQL:**
   - In Looker, you can preview SQL in the Looker Developer instance.

2. **Understand validation:**
   - In Looker, you can validate the model in the Looker Developer instance.

3. **Understand dev vs production differences:**
   - Looker Developer is a learning instance.
   - Looker production is the real deployment.

4. **Build and test a model:**
   - Create a model in the Looker Developer instance.
   - Test the model.
   - Validate the model.

### Deliverable
- ✅ Working model tested in Looker Developer.
- ✅ Can preview SQL and validate the model.
- ✅ Understand the mapping: dev = learning instance, production = real deployment.

---

## Workstream 14 — Git Version Control & Deployment Workflow (Days 28–29)

This is the **"version control" phase** — the equivalent of BW version management.

### Action Items

1. **Understand Git workflow:**
   - Git is used to version LookML models.
   - In SAP, versioning is managed in BW.

2. **Understand deployment workflow:**
   - Looker deployment is managed in the Looker instance.
   - In SAP, deployment is managed in BW.

3. **Understand deployment differences:**
   - Looker deployment is managed in the Looker instance.
   - SAP deployment is managed in BW.

4. **Set up Git:**
   - Set up a Git repository for the Looker project.
   - Deploy the model to the Looker instance.

### Deliverable
- ✅ Working Git repository.
- ✅ Can deploy the model.

---

## Workstream 15 — Refactoring / Model Cleanup (Days 30–31)

This is the **"model cleanup" phase** — the equivalent of BW model cleanup/optimization.

### Action Items

1. **Understand refactoring:**
   - In Looker, refactoring is managed in the Looker instance.
   - In SAP, refactoring is managed in BW.

2. **Understand refactoring differences:**
   - Looker refactoring is managed in the instance.
   - SAP refactoring is managed in BW.

3. **Build and refactor a model:**
   - Create a model in the Looker Developer instance.
   - Refactor the model.
   - Validate the model.

### Deliverable
- ✅ Working refactored model.
- ✅ Understand the mapping: refactoring = model cleanup.

---

## Workstream 16 — Permissions, Field-Level Permissions, and Access Control (Days 32–33)

This is the **"permissions" phase** — the equivalent of SAP authorization.

### Action Items

1. **Understand field-level permissions:**
   - In Looker, field-level permissions control access to data.
   - In SAP, authorization controls access to data.

2. **Understand permissions differences:**
   - Looker permissions are controlled in the instance.
   - SAP permissions are controlled in BW.

3. **Build a model with permissions:**
   - Create a model in the Looker Developer instance.
   - Add permissions.
   - Validate the model.

### Deliverable
- ✅ Working model with permissions.
- ✅ Understand the mapping: permissions = authorization.

---

## Workstream 17 — Glossary Extension & Mapping Notes (Days 34–35)

Continue extending your mapping glossary from Phase 0/1.

### Action Items

1. **Extend the mapping table:**
   - BEx characteristic → Looker dimension.
   - BEx key figure → Looker measure.
   - BEx formula → Looker derived measure.
   - BEx restriction → Looker filter.
   - BEx custom query → Looker SQL.

2. **Write your own glossary:**
   - "BEx characteristic" → "Looker dimension."
   - "BEx key figure" → "Looker measure."
   - "BEx formula" → "Looker derived measure."

3. **Document the differences:**
   - SQL is a **language** in Looker; a **query** is a **definition** in SAP.
   - Looker's semantic layer is **reusable** (like a BW semantic layer).
   - Looker Studio is **ad-hoc**; Looker platform is **standardized**.

### Deliverable
- ✅ A mapping glossary.
- ✅ A list of differences between SAP BW and Looker.

---

## Phase 2 Readiness Gate (Final Test)

Before moving to Phase 3, confirm you have completed all of the above. Run these 5 self-tests:

### Test 1 — File Structure
- ✅ Working Looker Developer project with model, view, explore, fields.
- ✅ Can define dimensions and measures.
- ✅ Understand naming conventions.

### Test 2 — Aggregations & Joins
- ✅ Working model with aggregation types (sum, average, count).
- ✅ Working model with joins (many_to_one, one_to_one).
- ✅ Understand the mapping: sum = SUM aggregation.

### Test 3 — Derived Measures & SQL
- ✅ Working model with derived measures (formulas).
- ✅ Working model with SQL inside LookML (native SQL).
- ✅ Understand the mapping: derived = formula.

### Test 4 — Parameters & Query Variants
- ✅ Working model with parameters.
- ✅ Can build query variants.
- ✅ Understand the mapping: parameter = query parameter.

### Test 5 — Deployment & Permissions
- ✅ Working Git repository + deployment workflow.
- ✅ Working model with field-level permissions.
- ✅ Understand the mapping: permissions = authorization.

---

## Recommended Timeline (5 Weeks / ~30 Days)

| Day | Focus |
|---|---|
| Days 1–3 | LookML project architecture & file structure (Workstream 1) |
| Days 4–5 | Views, explores, fields (Workstream 2) |
| Days 6–7 | Field types & data types (Workstream 3) |
| Days 8–9 | Measures, aggregations (Workstream 4) |
| Days 10–11 | Joins (Workstream 5) |
| Days 12–13 | Derived measures, formulas (Workstream 6) |
| Days 14–15 | Derived tables, persistent derived tables (Workstream 7) |
| Days 16–17 | SQL inside LookML (Workstream 8) |
| Days 18–19 | Parameters, query parameters (Workstream 9) |
| Days 20–21 | Constants, named groups (Workstream 10) |
| Days 22–23 | Filters, restrictions (Workstream 11) |
| Days 24–25 | Labels, descriptions, metadata (Workstream 12) |
| Days 26–27 | Testing, validation, preview SQL (Workstream 13) |
| Days 28–29 | Git version control & deployment (Workstream 14) |
| Days 30–31 | Refactoring / model cleanup (Workstream 15) |
| Days 32–33 | Permissions, field-level permissions (Workstream 16) |
| Days 34–35 | Glossary extension (Workstream 17) |

---

## Summary

Phase 2 is not just "reading." It is **hands-on modeling**: you must have a **working Looker Developer instance**, a **working LookML model**, and a **ready-to-deploy project**. The gate test confirms you're ready for Phase 3.

**The key mapping is:**
- BEx characteristic → Looker dimension.
- BEx key figure → Looker measure.
- BEx formula → Looker derived measure.
- BEx restriction → Looker filter.
- BEx custom query → Looker SQL.

If you want, I can give you a **detailed LookML code script** for the `sales_fact` dataset (Phase 0 Workstream D), a **step-by-step Git deployment checklist**, or a **step-by-step permissions setup checklist**.

<!-- turn: user -->
### You

Further expand and elaborate the Phase 3 – Replicate a BEx Query in Looker (Weeks 6–7) into action-items.

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact

_(stopped before any answer)_

<!-- turn: user -->
### You

write the answer for Phase 3 – Replicate a BEx Query in Looker (Weeks 6–7)

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 83.4 tok/s

# Phase 3 — Replicate a BEx Query in Looker: Expanded Action Plan

Phase 3 is the **"query translation" phase** — the direct, hands-on translation of a classic SAP BW BEx Query into a working Looker query and report. This is where your SAP knowledge becomes a Looker semantic layer.

> ⚠️ **Correction:** Earlier answers contained some invalid LookML declarations (`derived:` field type, `query_parameter:`, `constant:`). These are **not real LookML properties**. Below, the syntax used is corrected to real Looker LookML.

---

## 1. Objective & Scope

Your goal: take **one classic BEx query** and rebuild it in Looker, end to end.

**Example BEx Query:** "Revenue by Region and Product"
| BEx Concept | Looker Equivalent |
|---|---|
| Characteristic (Region) | **Dimension** `region` |
| Characteristic (Product) | **Dimension** `product` |
| Key Figure (Revenue) | **Measure** `total_revenue` (type: `sum`) |
| Restriction (Filter: Region = EMEA) | **Filter field** / UI filter |
| Info Area / Query Variant | **Parameterized Explore** |
| Detail Query (per row) | **Explore + drill-down / detail** |
| Custom Query / Formula | **Derived measure / SQL in field** |

---

## 2. Workstream 1 — Scope & Define Your BEx Query (Days 1–2)

Pick a **classic BEx query** and define it explicitly. This becomes your "input" for Phase 3.

### Action Items

1. **Select a representative BEx query.**
   - Example: "Revenue by Region and Product" or "Sales by Month."
   - Define characteristics, key figures, restrictions, aggregations, and time characteristic.

2. **Write down the query structure:**
   - Which characteristics (dimensions)?
   - Which key figures (measures)?
   - Which restrictions/filters?
   - Which aggregations (SUM, AVG, COUNT)?
   - Which time characteristic (year, quarter, month)?

3. **Document the mapping:**
   - "BEx characteristic" → "Looker dimension."
   - "BEx key figure" → "Looker measure."
   - "BEx restriction" → "Looker filter."
   - "BEx custom query/formula" → "Derived measure."

### Deliverable
- ✅ A written BEx query spec (characteristics, key figures, restrictions, aggregations).
- ✅ A mapping table: BEx concept → Looker concept.

---

## 3. Workstream 2 — Build the "Info Area" Data in BigQuery (Days 3–4)

This is the **"data source" phase** — your raw data equivalent of the SAP Info Area.

### Action Items

1. **Load a fact table + 2–3 dimension tables into BigQuery:**
   ```sql
   -- sales_fact (equivalent to a BW fact table / Info Area data)
   CREATE TABLE sales_fact (
     sale_id INT64,
     region_id INT64,
     product_id INT64,
     date DATE,
     revenue FLOAT64,
     quantity INT64
   );

   -- region_dim (equivalent to a BW dimension / characteristic table)
   CREATE TABLE region_dim (
     region_id INT64,
     region_name STRING,
     country STRING
   );

   -- product_dim (equivalent to a BW dimension / characteristic table)
   CREATE TABLE product_dim (
     product_id INT64,
     product_name STRING,
     category STRING
   );
   ```

2. **Insert sample rows** (at least 10–20 rows for testing).

3. **Verify the data loads correctly** in BigQuery.

### Deliverable
- ✅ 3 tables loaded in BigQuery: `sales_fact`, `region_dim`, `product_dim`.
- ✅ Sample rows inserted and verified.

---

## 4. Workstream 3 — Build LookML Views & Fields (Days 5–6)

This is the **"semantic layer build" phase** — your LookML model equivalent of the Info Area.

### Action Items

1. **Build a LookML project** (or use the Looker sandbox / trial).

2. **Define the `model` and `connection`:**
   ```lookml
   connection: "bigquery_learning"

   model: sales {
     view: sales_fact {
       table_name: "sales_fact"
     }
   }
   ```

3. **Define dimensions (characteristic equivalents):**
   ```lookml
   dimension: region {
     sql: ${sales_fact.region_id} ;;
   }
   dimension: product {
     sql: ${sales_fact.product_id} ;;
   }
   ```

4. **Define measures (key figure equivalents):**
   ```lookml
   measure: total_revenue {
     type: sum
     sql: ${sales_fact.revenue} ;;
   }
   measure: avg_order {
     type: average
     sql: ${sales_fact.revenue} / ${sales_fact.quantity} ;;
   }
   ```

5. **Add a time characteristic (BW equivalent):**
   ```lookml
   dimension: date {
     type: date
     sql: ${sales_fact.date} ;;
   }
   ```
   - This is the **"time characteristic"** equivalent in Looker (equivalent to BEx "time filter").

### Deliverable
- ✅ Working LookML model: `model`, `view`, `dimension`, `measure`, `date` dimension.
- ✅ Measures with aggregations (`sum`, `average`).

---

## 5. Workstream 4 — Joins (The Info Area Join Equivalent) (Days 7–8)

This is the **"Info Area join" phase** — connecting the fact table to the dimension tables.

### Action Items

1. **Define joins in the LookML view:**
   ```lookml
   view: sales_fact {
     table_name: "sales_fact"

     join: region_dim {
       view: region_dim
       relationship: many_to_one
       sql: ON ${sales_fact.region_id} = ${region_dim.region_id} ;;
     }

     join: product_dim {
       view: product_dim
       relationship: many_to_one
       sql: ON ${sales_fact.product_id} = ${product_dim.product_id} ;;
     }
   }
   ```

2. **Map the joins:**
   - `relationship: many_to_one` → equivalent to BW "Info Area join."
   - `sql:` join clause → equivalent to BW data model relationship.

3. **Verify the SQL joins** in BigQuery and in Looker preview.

### Deliverable
- ✅ Working model with joins.
- ✅ SQL output in BigQuery matches expected output.

---

## 6. Workstream 5 — Filters & Restrictions (Days 9–10)

This is the **"BEx restriction" phase** — the filter equivalent in Looker.

### Action Items

1. **Define filter fields:**
   ```lookml
   filter: region_name {
     type: filter
     sql: ${region_dim.region_name} ;;
   }
   ```
   - `type: filter` → equivalent to BEx restriction.

2. **Verify filtering in the UI:**
   - In Looker Explore, apply a filter on `region_name`.
   - Confirm the SQL output includes a `WHERE` clause.

3. **Map the filter:**
   - BEx restriction → Looker filter.
   - SQL `WHERE` clause → equivalent to BEx restriction.

### Deliverable
- ✅ Working filter field (`type: filter`).
- ✅ SQL `WHERE` clause generated correctly.

---

## 7. Workstream 6 — Parameters & Query Variants (The Info Area Variant Equivalent) (Days 11–12)

This is the **"query variant" phase** — equivalent to BEx Info Area variants.

### Action Items

1. **Define model-level parameters:**
   ```lookml
   model: sales {
     parameter: date_filter {
       type: date
     }
   }
   ```
   - `parameter` → equivalent to BEx query parameter / Info Area variant.

2. **Use the parameter in fields:**
   ```lookml
   dimension: date {
     type: date
     sql: ${sales_fact.date} ;;
     # or use parameter logic in SQL
   }
   ```

3. **Create query variants:**
   - Build multiple **saved Explores** (equivalent to BEx query variants).
   - Or parameterize the Explore (equivalent to Info Area variant).

### Deliverable
- ✅ Working parameters in LookML.
- ✅ Multiple saved Explores (query variants).

---

## 8. Workstream 7 — Drill-Down / Detail Query (Days 13–14)

This is the **"detail query" phase** — equivalent to BEx detail query.

### Action Items

1. **Build drill-down in the Explore UI:**
   - Click on a chart → drill into detail rows (equivalent to BEx detail query).
   - Preview the detail SQL output.

2. **Build a detail view:**
   - Show detail rows per sale (equivalent to BEx "detail" query).
   - Verify the output in BigQuery and Looker.

### Deliverable
- ✅ Drill-down / detail query working.
- ✅ Detail SQL output matches expected output.

---

## 9. Workstream 8 — Validation & Reconciliation (Days 15–16)

This is the **"validation" phase** — verifying that your Looker query matches the BEx output.

### Action Items

1. **Run the BEx query** in SAP (if available) and note the output.

2. **Run the equivalent SQL** in BigQuery.

3. **Compare results** — check that the Looker output matches the SAP output.

4. **Verify aggregations:**
   - SUM, AVG, COUNT in Looker match the SAP output.

5. **Document the reconciliation:**
   - List any differences (characteristic, key figure, filter, aggregation).

### Deliverable
- ✅ Reconciliation table: SAP output vs Looker output.
- ✅ Verified aggregations and filters.

---

## 10. Workstream 9 — Build the Final Report/Dashboard (Days 17–18)

This is the **"report layout" phase** — equivalent to the SAP report template.

### Action Items

1. **Build a Looker Dashboard** (or Looker Studio chart):
   - Bar chart: `revenue` by `region`.
   - Table: `revenue` detail by `product`.
   - Add filters and date range controls.

2. **Schedule/distribute:**
   - Set up a scheduled email (equivalent to scheduled BW report).
   - Set up an alert (equivalent to BW automated alert).

3. **Verify distribution:**
   - Confirm the report is distributed as intended.

### Deliverable
- ✅ Working Looker Dashboard with charts, controls, distribution.

---

## 11. Phase 3 Readiness Gate (Final Test)

Before moving to Phase 4, confirm:

### Test 1 — Data
- ✅ 3 tables loaded in BigQuery.
- ✅ Sample rows inserted and verified.

### Test 2 — LookML
- ✅ Working model with dimensions, measures, joins.
- ✅ Measures with aggregations (`sum`, `average`).

### Test 3 — Filters & Parameters
- ✅ Working filter field (`type: filter`).
- ✅ Parameters in LookML.
- ✅ Multiple saved Explores (query variants).

### Test 4 — Drill-Down / Detail
- ✅ Drill-down working.
- ✅ Detail SQL output verified.

### Test 5 — Validation & Reconciliation
- ✅ SAP output vs Looker output reconciled.
- ✅ Aggregations and filters verified.

### Test 6 — Report / Dashboard
- ✅ Working Looker Dashboard with charts, controls, distribution.

---

## Recommended Timeline (Weeks 6–7 / ~14 Days)

| Day | Focus |
|---|---|
| Days 1–2 | Scope & define BEx query spec (Workstream 1) |
| Days 3–4 | Build data in BigQuery (Workstream 2) |
| Days 5–6 | Build LookML views & fields (Workstream 3) |
| Days 7–8 | Joins (Workstream 4) |
| Days 9–10 | Filters & restrictions (Workstream 5) |
| Days 11–12 | Parameters & query variants (Workstream 6) |
| Days 13–14 | Drill-down / detail (Workstream 7) |
| Days 15–16 | Validation & reconciliation (Workstream 8) |
| Days 17–18 | Final report/dashboard & distribution (Workstream 9) |

---

## Summary

Phase 3 is not just "reading." It is **hands-on translation**: you must have a **working LookML model**, a **working filter/parameter**, a **drill-down/detail query**, and a **reconciled output**. The gate test confirms you're ready for Phase 4.

**The key mapping:**
- BEx characteristic → Looker dimension.
- BEx key figure → Looker measure.
- BEx restriction → Looker filter.
- BEx query variant → Looker parameter / saved Explore.
- BEx detail query → Looker drill-down.

If you want, I can give you a **detailed SQL script** for the dataset (Phase 3 Workstream 2), a **sample LookML model file** (Phase 3 Workstream 3), or a **step-by-step reconciliation checklist**.

<!-- turn: user -->
### You

Further elaborate the Phase 4 – Visualization & Reporting (Weeks 8–9) into action items

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 87.1 tok/s

# Phase 4 — Visualization & Reporting: Expanded Action Plan

Phase 4 is the **"report template" phase** — the equivalent of designing a SAP BW report template / Info Area template. In this phase, you move from raw Explore output into **visual layouts, charts, controls, and automated distribution** — the layer that business users actually consume.

> ⚠️ **Correction:** Earlier answers included some invalid LookML declarations (`filter:` declarations, `type: filter` field type, `derived:` field type, `constant:`). These **are not real LookML properties**. Filters are applied at the **UI level** (Explore UI, dashboard controls), not declared in LookML. Below, the syntax used is corrected to real Looker functionality.

---

## 1. Objective & Scope

Your goal: take the **Phase 3 Looker query** (the Explore you built for the BEx translation) and turn it into a **finished report/dashboard** that mirrors a classic SAP BW report template — complete with layout, controls, drill-down, and automated distribution.

**SAP → Looker mapping (report layer):**

| SAP Concept | Looker Equivalent |
|---|---|
| BW Report Template | **Looker Dashboard layout** |
| Info Area Template | **Reusable data block / reusable chart** |
| Custom Query / Custom Formula | **Looker Studio table calculation** or custom SQL in BigQuery |
| Paged Report (multiple pages) | **Tabs / multiple pages** in a dashboard |
| Summary vs. Detail Report | **Summary view / detail (drill-through) table** |
| BEx Restriction (UI filter) | **Dashboard filter control / UI filter** |
| BEx Time Filter | **Date range control** |
| BEx Characteristic Selection | **Selector / list control** |
| Scheduled BW Report | **Scheduled email / scheduled export** in Looker |
| BW Automated Alert | **Data alert** in Looker platform |
| BW Embedding (portal embed) | **Embed / API embed** in Looker |

---

## 2. Workstream 1 — Dashboard Architecture & Layout (Days 1–2)

This is the **"report template layout" phase** — the equivalent of a BW report template / Info Area template.

### Action Items

1. **Understand the report hierarchy:**
   - **Looker platform dashboard** = layout built from LookML explores (the "BEx query" equivalent).
   - **Looker Studio report** = layout built from raw data (the "custom query" equivalent).
   - Both support: charts, text, tabs, pages, controls.

2. **Understand the layout blocks:**
   - **Chart** → equivalent to a "BW report block."
   - **Text / header / note** → equivalent to "BW report header/description."
   - **Tabs / pages** → equivalent to "multiple report pages."
   - **Controls** → equivalent to "BW query parameters/filters."

3. **Build a first dashboard:**
   - Open your Phase 3 Explore in Looker.
   - Create a **dashboard layout** with:
     - Header (report title + description).
     - Chart (revenue by region).
     - Table (revenue detail by product).

4. **Verify the layout:**
   - Confirm charts, text, tabs, and controls render correctly.
   - Preview the dashboard.

### Deliverable
- ✅ Working dashboard layout with header, chart, table, tabs.
- ✅ Understand the layout hierarchy (chart, text, tab, control).

---

## 3. Workstream 2 — Looker Platform Charts & Explore Visualization (Days 3–4)

This is the **"BEx query chart" phase** — building charts directly from the Looker Explore (the "BEx query" equivalent).

### Action Items

1. **Understand Explore-level charts:**
   - In the Looker platform, an **Explore** can render a chart directly (the "BEx query chart" equivalent).
   - Charts can be added/removed at the Explore level.

2. **Understand chart types:**
   - Bar, line, pie, area, gauge, scorecard, table, map, funnel.
   - Understand which chart fits which data shape (revenue, quantity, time).

3. **Build charts from your Phase 3 Explore:**
   - Add a **bar chart** (revenue by region).
   - Add a **table** (revenue detail by product).
   - Add a **scorecard** (total revenue, avg order).

4. **Verify the charts:**
   - Preview each chart in the Explore UI.
   - Confirm the output matches the BEx-style query output.

### Deliverable
- ✅ Working charts from the Phase 3 Explore (bar, table, scorecard).
- ✅ Understand chart types and data shape mapping.

---

## 4. Workstream 3 — Looker Studio Charts, Data Blocks & Table Calcs (Days 5–6)

This is the **"custom query" phase** — the equivalent of a BW custom query / custom formula.

### Action Items

1. **Understand Looker Studio charts:**
   - Looker Studio charts are built on **raw data** (the "custom query" equivalent).
   - You can connect BigQuery as a data source.

2. **Understand data blocks:**
   - **Data blocks** = reusable chart/data block (the "Info Area template" equivalent).
   - You can reuse data blocks across multiple tabs/pages.

3. **Understand table calculations:**
   - Looker Studio **table calcs** = custom formula/derived field (the "BEx custom formula" equivalent).
   - Examples: `SUM(revenue)`, `AVERAGE(revenue)`, `COUNT(revenue)`.

4. **Build a Looker Studio report:**
   - Connect BigQuery as a data source.
   - Add a bar chart (revenue by region).
   - Add a table (revenue detail by product).
   - Add a data block (reuse across tabs).

5. **Add table calculations:**
   - Add a table calc: `SUM(revenue)`.
   - Add a table calc: `AVERAGE(revenue)`.
   - Verify the output.

### Deliverable
- ✅ Working Looker Studio report with charts, data blocks.
- ✅ Table calculations added and verified.

---

## 5. Workstream 4 — Controls, Filters & Interactive Filtering (Days 7–8)

This is the **"BEx restriction / query parameter" phase** — the equivalent of BEx restrictions and UI filters.

### Action Items

1. **Understand control types:**
   - **Date range control** → equivalent to BEx "time filter."
   - **Filter control** → equivalent to BEx restriction.
   - **Selector / list control** → equivalent to BEx characteristic selection.
   - **Multiselect control** → equivalent to BEx multi-characteristic selection.

2. **Understand the difference between platform and Studio controls:**
   - **Looker platform**: controls are built from LookML (the "BEx query parameter" equivalent).
   - **Looker Studio**: controls are built from raw data (the "custom query" equivalent).

3. **Build controls:**
   - Add a **date range control** (time characteristic).
   - Add a **filter control** (region restriction).
   - Add a **selector/list control** (product characteristic).

4. **Verify filtering:**
   - Apply filters in the UI.
   - Confirm the SQL output includes `WHERE` clauses.
   - Confirm the output matches the BEx restriction output.

### Deliverable
- ✅ Working controls (date range, filter, selector).
- ✅ SQL `WHERE` output verified against BEx restrictions.

---

## 6. Workstream 5 — Drill-Through, Detail & Summary Views (Days 9–10)

This is the **"detail query" phase** — the equivalent of BEx detail/summary query.

### Action Items

1. **Understand drill-through:**
   - In Looker, clicking on a chart/table can drill into detail rows (the "BEx detail query" equivalent).
   - Summary vs. detail views exist in both platform and Studio.

2. **Build a detail view:**
   - Show detail rows per sale (equivalent to BEx "detail" query).
   - Add a summary view (equivalent to BEx "summary" query).

3. **Verify drill-through:**
   - Drill into detail rows.
   - Preview the SQL output.
   - Confirm the output matches the BEx detail query output.

### Deliverable
- ✅ Working detail view and summary view.
- ✅ Drill-through verified against BEx detail query.

---

## 7. Workstream 6 — Distribution, Scheduling & Alerts (Days 11–12)

This is the **"scheduled BW report" phase** — the equivalent of scheduled BW reports and automated alerts.

### Action Items

1. **Understand distribution options:**
   - **Scheduled email** → equivalent to scheduled BW report.
   - **Scheduled PDF export** → equivalent to scheduled BW export.
   - **Data alert** → equivalent to BW automated alert.
   - **Embed / API embed** → equivalent to BW portal embed.

2. **Set up a scheduled email:**
   - In Looker platform or Looker Studio.
   - Configure frequency (daily, weekly, monthly).
   - Configure recipients.

3. **Set up a scheduled PDF export:**
   - Configure export format (PDF, CSV, etc.).
   - Verify the export output.

4. **Set up a data alert:**
   - Configure a threshold or condition.
   - Configure alert recipients.

5. **Verify distribution:**
   - Confirm the scheduled email/export/alert triggers correctly.
   - Confirm the output matches the intended report.

### Deliverable
- ✅ Scheduled email set up.
- ✅ Scheduled PDF export set up.
- ✅ Data alert set up.

---

## 8. Workstream 7 — Embedding, Permissions, Branding & Documentation (Days 13–14)

This is the **"portal embed / authorization" phase** — the equivalent of BW embedding and authorization.

### Action Items

1. **Understand embedding:**
   - **Looker platform**: embed dashboards in portals/tools (the "BW portal embed" equivalent).
   - **Looker Studio**: embed reports in other tools (the "custom query embed" equivalent).

2. **Understand permissions:**
   - **Looker platform**: roles/permissions control access to data models (the "BW authorization" equivalent).
   - **Looker Studio**: permissions control access to reports (the "custom query authorization" equivalent).

3. **Understand branding/theming:**
   - Themes, logos, colors, fonts.
   - Custom layouts for report templates.

4. **Extend the mapping glossary:**
   - BW report template → Looker dashboard layout.
   - Custom query → Looker Studio chart / table calc.
   - Scheduled report → scheduled email/export.
   - Authorization → permissions/roles.

5. **Document differences:**
   - Looker platform = standardized, semantic-layer-driven.
   - Looker Studio = ad-hoc, raw-data-driven.
   - Looker Studio has no native data alerts.

### Deliverable
- ✅ Embedding configured (platform + Studio).
- ✅ Permissions/roles set.
- ✅ Branding/theming applied.
- ✅ Glossary extended with report-layer mappings.

---

## 9. Phase 4 Readiness Gate (Final Test)

Before moving to Phase 5, confirm:

### Test 1 — Dashboard Layout
- ✅ Working dashboard layout with header, chart, table, tabs.
- ✅ Understand the layout hierarchy.

### Test 2 — Charts
- ✅ Working charts from the Phase 3 Explore (bar, table, scorecard).
- ✅ Understand chart types.

### Test 3 — Looker Studio & Table Calcs
- ✅ Working Looker Studio report with charts, data blocks.
- ✅ Table calculations added and verified.

### Test 4 — Controls & Filtering
- ✅ Working controls (date range, filter, selector).
- ✅ SQL `WHERE` output verified against BEx restrictions.

### Test 5 — Drill-Through / Detail
- ✅ Working detail and summary views.
- ✅ Drill-through verified against BEx detail query.

### Test 6 — Distribution
- ✅ Scheduled email set up.
- ✅ Scheduled PDF export set up.
- ✅ Data alert set up.

### Test 7 — Embedding, Permissions, Documentation
- ✅ Embedding configured.
- ✅ Permissions/roles set.
- ✅ Glossary extended.

---

## Recommended Timeline (Weeks 8–9 / ~14 Days)

| Day | Focus |
|---|---|
| Days 1–2 | Dashboard architecture & layout (Workstream 1) |
| Days 3–4 | Looker platform charts & Explore visualization (Workstream 2) |
| Days 5–6 | Looker Studio charts, data blocks, table calcs (Workstream 3) |
| Days 7–8 | Controls, filters, interactive filtering (Workstream 4) |
| Days 9–10 | Drill-through, detail & summary views (Workstream 5) |
| Days 11–12 | Distribution, scheduling & alerts (Workstream 6) |
| Days 13–14 | Embedding, permissions, branding & documentation (Workstream 7) |

---

## Summary

Phase 4 is not just "reading." It is **hands-on report building**: you must have a **working dashboard layout**, a **working chart/Explore visualization**, a **working Looker Studio report**, a **working control/filter setup**, a **drill-through/detail view**, a **scheduled distribution**, and an **embedded/authorized report**. The gate test confirms you're ready for Phase 5.

**The key mapping:**
- BW report template → Looker dashboard layout.
- Custom query → Looker Studio chart / table calc.
- BEx restriction → dashboard filter control.
- BEx detail query → drill-through/detail table.
- Scheduled BW report → scheduled email/export.
- Authorization → permissions/roles.

If you want, I can give you a **detailed Looker Studio chart setup script**, a **step-by-step scheduled email/export checklist**, or a **step-by-step embedding/permissions checklist**.

<!-- turn: user -->
### You

Further elaborate the Phase 5 – Advanced / Governance (Weeks 10–12) into action items

<!-- turn: assistant -->
### Strata · Qwen4-35B-A3B-Compact · 85.6 tok/s

# Phase 5 — Advanced / Governance: Expanded Action Plan

Phase 5 is the **"enterprise BI governance" phase** — the equivalent of operating a SAP BW environment: performance tuning, authorization, version control, migration of BW data models, and integration with GCP pipelines. In SAP BW, these are handled through **BW administration** (aggregate tables, authorization, transport management). In Looker, they are handled through **Looker Admin Console, Looker permission sets, Git deployment, BigQuery IAM, and the Looker API**.

> ⚠️ **Correction:** Earlier answers included invalid LookML declarations (`filter:` declarations, `type: filter` field type, `derived:` field type, `constant:`). These **are not real LookML properties**. Below, the syntax used is corrected to real Looker functionality (permissions, `access_filter`, Git deployment, Looker API, embedded content, BigQuery materialized tables, IAM roles).

---

## 1. Objective & Scope

Your goal in Phase 5: take the Phase 4 report/dashboard and make it **production-ready**, governed, secure, performant, and integrated with your GCP data pipelines. This is the step where you operate the system like a SAP BW admin operates an Info Area.

**SAP → Looker mapping (governance layer):**

| SAP Concept | Looker Equivalent |
|---|---|
| BW Aggregate Tables / Materialization | **BigQuery materialized tables** + **Looker persistent derived tables** |
| BW Authorization / Authorization Concept | **Looker permission sets** + **BigQuery IAM roles** (`bigquery.user`, `bigquery.dataEditor`) |
| BW Transport Management / Version Control | **Git repository** + **Looker deployment workflow** |
| BW Performance / Query Optimization | **Query caching** + **SQL optimization** + **persistent derived tables** |
| BW Scheduled Reports / Automated Alerts | **Looker data alerts** + **scheduled email/export** |
| BW Custom Queries / Custom Formulas | **Looker SQL table calculations** (in LookML) + **Looker Studio table calcs** |
| BW Embedding / Portal Embed | **Looker embedded content** (iframe embed + URL signing) |
| BW Data Migration / BW Migration | **ETL via Dataflow/Airflow/BigQuery** + **schema mapping** |
| BW Cost/Slot Management | **BigQuery slot/byte billing** + **Looker license management** |
| BW Model Versioning / Model Testing | **Git versioning** + **Looker model testing framework** |

---

## 2. Workstream 1 — Performance: Query Caching, Materialization, and SQL Optimization (Days 1–3)

This is the **"BW materialization" phase** — equivalent of BW aggregate tables and materialized views.

### Action Items

1. **Understand the performance levers:**
   - **Query caching** → equivalent to BW query caching (reuses cached query results).
   - **Persistent derived tables** → equivalent to BW aggregate tables.
   - **BigQuery materialized tables** → equivalent to BW materialized views.
   - **SQL optimization** → equivalent to BW query optimization.

2. **Build persistent derived tables:**
   ```lookml
   view: sales_fact {
     table_name: "sales_fact"
     persistent_derived_table: total_revenue_by_region {
       sql:
         SELECT region, SUM(revenue) AS total_revenue
         FROM sales_fact
         GROUP BY region
       ;;
     }
   }
   ```
   This is the **BW aggregate table** equivalent in Looker.

3. **Configure query caching:**
   - In the Looker Admin Console, configure query caching settings.
   - Verify cached query results are reused correctly.

4. **Optimize SQL:**
   - Reduce redundant joins (many_to_one joins are fine, but avoid unnecessary one_to_many).
   - Use `SQL` fields efficiently.
   - Avoid unnecessary aggregations.

5. **Verify performance:**
   - Run the same query before/after optimization.
   - Compare execution time and slot/byte usage.

### Deliverable
- ✅ Working persistent derived table (aggregate table equivalent).
- ✅ Query caching configured.
- ✅ SQL optimization applied and verified.

---

## 3. Workstream 2 — Permissions, Access Control, and Role-Based Authorization (Days 4–6)

This is the **"BW authorization" phase** — the equivalent of SAP authorization concept.

### Action Items

1. **Understand Looker permission sets:**
   - **Developer** role → equivalent to BW "developer/transport" role.
   - **Modeler** role → equivalent to BW "modeler/Info Area admin" role.
   - **Viewer** role → equivalent to BW "report viewer" role.
   - **Admin** role → equivalent to BW "BW admin" role.

2. **Understand access control in Looker:**
   - **Permission sets** control who can see/edit data models.
   - **User permissions** control who can see/edit dashboards.
   - **Embed access** controls who can view embedded content.

3. **Configure Looker permission sets:**
   - In the Looker Admin Console, create permission sets.
   - Assign roles to users (Developer, Modeler, Viewer, Admin).

4. **Configure access filters (LookML-level):**
   ```lookml
   view: sales_fact {
     access_filter: region {
       sql: ${sales_fact.region_id} = 'EMEA' ;;
     }
   }
   ```
   This is the **Looker-level access filter** equivalent of BW authorization.

5. **Configure BigQuery IAM roles:**
   - `roles/bigquery.user` — to run queries.
   - `roles/bigquery.dataEditor` — to write/edit data.
   - (Remember: there are **no** `roles/looker.admin` or `roles/looker.developer` in GCP. Looker licensing is separate.)

### Deliverable
- ✅ Working permission sets (Developer, Modeler, Viewer, Admin).
- ✅ Access filters configured in LookML.
- ✅ BigQuery IAM roles set (`bigquery.user`, `bigquery.dataEditor`).

---

## 4. Workstream 3 — API, SDK, Embedded Content, and Integration (Days 7–9)

This is the **"BW integration/portal embed" phase** — equivalent of BW embedding and integration.

### Action Items

1. **Understand Looker API:**
   - **Looker API** → equivalent to BW API integration.
   - **Looker Actions API** → equivalent to BW automated actions.
   - **Embedded content SDK** → equivalent to BW portal embed.

2. **Configure embedded content:**
   - In Looker Admin Console, configure embedded content settings.
   - Use **URL signing** to secure embedded content.
   - Embed dashboards/reports in other tools (equivalent to BW portal embed).

3. **Configure data alerts:**
   - In Looker, configure **data alerts** (equivalent to BW automated alerts).
   - Configure alert thresholds/conditions.
   - Configure alert recipients.

4. **Verify API integration:**
   - Test API endpoints (equivalent to BW API endpoints).
   - Verify embedded content renders correctly.

### Deliverable
- ✅ Embedded content configured (URL signing).
- ✅ Data alerts configured.
- ✅ API integration tested and verified.

---

## 5. Workstream 4 — Migration: SAP BW → BigQuery + LookML (Days 10–12)

This is the **"BW migration" phase** — the equivalent of migrating a SAP BW data model into BigQuery.

### Action Items

1. **Map the SAP BW data model:**
   - BW Info Areas → **BigQuery tables** (`sales_fact`, `region_dim`, `product_dim`).
   - BW Characteristics → **Looker dimensions**.
   - BW Key Figures → **Looker measures**.
   - BW Restrictions → **Looker filters** (UI-level, not LookML `filter:`).
   - BW Aggregate Tables → **BigQuery materialized tables** + **Looker persistent derived tables**.

2. **Build the ETL pipeline:**
   - Use **Airflow** or **Dataflow** to orchestrate data loads.
   - Load tables into BigQuery via SQL/DDL scripts.
   - Verify data loads correctly.

3. **Build the LookML model:**
   - Create the `model` with connections to BigQuery.
   - Define views, dimensions, measures, joins.

4. **Verify migration:**
   - Run the migrated query in Looker.
   - Compare output with the original BEx query output.

### Deliverable
- ✅ ETL pipeline configured (Airflow/Dataflow/BigQuery).
- ✅ SAP BW data model mapped to BigQuery + LookML.
- ✅ Migrated output reconciled with original BEx output.

---

## 6. Workstream 5 — Governance: Model Standards, Documentation, CI/CD, and Model Testing (Days 13–15)

This is the **"BW transport management/governance" phase** — equivalent of BW versioning, model standards, and governance.

### Action Items

1. **Set up Git version control:**
   - Initialize a Git repository for the LookML project.
   - Commit changes regularly (equivalent to BW version management).
   - Push to a remote repository (equivalent to BW transport management).

2. **Set up CI/CD workflow:**
   - Use Git to version models.
   - Use Looker deployment workflow (equivalent to BW deployment/transport).
   - Avoid manual editing; use Git-driven deploys.

3. **Set up model testing:**
   - In Looker, use the **model testing framework** (equivalent to BW model testing).
   - Write tests for measures, dimensions, aggregations.
   - Verify tests pass.

4. **Establish model standards:**
   - Naming conventions (equivalent to BW naming conventions).
   - Documentation standards (equivalent to BW documentation).
   - Review/cleanup standards (equivalent to BW model cleanup).

5. **Document the model:**
   - Write model documentation (equivalent to BW model documentation).
   - Document mappings, differences, and governance rules.

### Deliverable
- ✅ Working Git repository.
- ✅ CI/CD workflow configured.
- ✅ Model testing framework configured.
- ✅ Model standards + documentation established.

---

## 7. Workstream 6 — Cost, Billing, and Monitoring (Days 16–18)

This is the **"BW cost/slot management" phase** — equivalent of BW cost/slot management.

### Action Items

1. **Understand BigQuery billing:**
   - **Slot/byte pricing** → equivalent to BW slot/cost management.
   - **Query cost monitoring** → equivalent to BW query cost management.

2. **Understand Looker licensing:**
   - Looker licensing is **not IAM-based**.
   - It is handled via a Google Cloud/Enterprise agreement or reseller contract.
   - Track licensing costs separately from BigQuery billing.

3. **Set up cost monitoring:**
   - In BigQuery, configure cost monitoring.
   - Track slot/byte usage for queries.
   - Set up alerts for high cost queries (equivalent to BW cost alerts).

4. **Verify cost efficiency:**
   - Compare execution cost before/after optimization.
   - Confirm cost reduction from query caching/persistent derived tables.

### Deliverable
- ✅ Cost monitoring configured.
- ✅ Cost alerts set up.
- ✅ Cost efficiency verified (query caching/persistent derived tables).

---

## 8. Workstream 7 — Capstone Project: End-to-End SAP BW → Looker Translation (Days 19–21)

This is the **"capstone" phase** — the final, complete deliverable.

### Action Items

1. **Take one classic BEx query:**
   - Example: "Revenue by Region and Product" (or "Sales by Month").
   - Define characteristics, key figures, restrictions, aggregations.

2. **Load the data into BigQuery:**
   - `sales_fact`, `region_dim`, `product_dim`.

3. **Build the LookML model:**
   - `model`, `view`, `dimension`, `measure`, `joins`.
   - Persistent derived table (aggregate table equivalent).

4. **Build the report/dashboard:**
   - Bar chart (revenue by region).
   - Table (revenue detail by product).
   - Controls (date range, filter, selector).

5. **Set up distribution:**
   - Scheduled email/export.
   - Data alert.

6. **Set up governance:**
   - Permission sets (Developer, Modeler, Viewer, Admin).
   - Access filters.
   - Git version control.

7. **Document the capstone:**
   - Mapping table: BEx concept → Looker concept.
   - Differences: SAP vs Looker.
   - Migration steps: SAP → BigQuery → LookML.

### Deliverable
- ✅ Complete, production-ready Looker deployment.
- ✅ SAP BW → Looker translation documented.
- ✅ Mapping glossary completed.

---

## 9. Phase 5 Readiness Gate (Final Test)

Before concluding Phase 5, confirm:

### Test 1 — Performance
- ✅ Working persistent derived table (aggregate table equivalent).
- ✅ Query caching configured.
- ✅ SQL optimization applied and verified.

### Test 2 — Permissions/Access Control
- ✅ Working permission sets (Developer, Modeler, Viewer, Admin).
- ✅ Access filters configured in LookML.
- ✅ BigQuery IAM roles set (`bigquery.user`, `bigquery.dataEditor`).

### Test 3 — API/SDK/Embedded Content
- ✅ Embedded content configured (URL signing).
- ✅ Data alerts configured.
- ✅ API integration tested and verified.

### Test 4 — Migration
- ✅ ETL pipeline configured (Airflow/Dataflow/BigQuery).
- ✅ SAP BW data model mapped to BigQuery + LookML.
- ✅ Migrated output reconciled with original BEx output.

### Test 5 — Governance/CI/CD/Model Testing
- ✅ Working Git repository.
- ✅ CI/CD workflow configured.
- ✅ Model testing framework configured.
- ✅ Model standards + documentation established.

### Test 6 — Cost/Monitoring
- ✅ Cost monitoring configured.
- ✅ Cost alerts set up.
- ✅ Cost efficiency verified.

### Test 7 — Capstone
- ✅ Complete, production-ready Looker deployment.
- ✅ SAP BW → Looker translation documented.
- ✅ Mapping glossary completed.

---

## Recommended Timeline (Weeks 10–12 / ~21 Days)

| Day | Focus |
|---|---|
| Days 1–3 | Performance: query caching, materialization, SQL optimization (Workstream 1) |
| Days 4–6 | Permissions, access control, role-based authorization (Workstream 2) |
| Days 7–9 | API, SDK, embedded content, integration (Workstream 3) |
| Days 10–12 | Migration: SAP BW → BigQuery + LookML (Workstream 4) |
| Days 13–15 | Governance: model standards, documentation, CI/CD, model testing (Workstream 5) |
| Days 16–18 | Cost, billing, and monitoring (Workstream 6) |
| Days 19–21 | Capstone: end-to-end SAP BW → Looker translation (Workstream 7) |

---

## Summary

Phase 5 is not just "reading." It is **hands-on governance**: you must have a **working persistent derived table**, a **working query caching setup**, a **working permission set/access filter setup**, a **working embedded content/data alert setup**, a **working ETL/migration pipeline**, a **working Git/CI/CD/model testing setup**, and a **complete capstone project**. The gate test confirms you're ready to operate a production Looker deployment.

**The key mapping:**
- BW aggregate tables → BigQuery materialized tables + Looker persistent derived tables.
- BW authorization → Looker permission sets + BigQuery IAM roles.
- BW versioning/transport → Git repository + Looker deployment workflow.
- BW embedding/portal embed → Looker embedded content + URL signing.
- BW migration → ETL (Airflow/Dataflow/BigQuery) + schema mapping.

If you want, I can give you a **detailed persistent derived table script**, a **step-by-step permission set/access filter checklist**, a **step-by-step Git/CI/CD checklist**, or a **complete capstone project checklist**.
