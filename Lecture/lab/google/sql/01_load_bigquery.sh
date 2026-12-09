#!/usr/bin/env bash
# Google track, step 1: load the Parquet files into BigQuery and create the semantic view.
# Run in Cloud Shell (upload the data/bq_*.parquet files first) or anywhere the gcloud SDK is installed.
# Usage:  PROJECT=my-gcp-project LOCATION=EU bash google/sql/01_load_bigquery.sh
set -euo pipefail
PROJECT="${PROJECT:?set PROJECT to your Google Cloud project id}"
LOCATION="${LOCATION:-EU}"

# Datasets: thelook = source tables, bw_lab = BW helper tables, sem = semantic views,
# looker_scratch = the scratch schema where Looker writes its PDTs (enable PDTs on the connection).
for ds in thelook bw_lab sem looker_scratch; do
  bq --location="$LOCATION" mk --dataset --force "$PROJECT:$ds"
done

for t in countries customers products orders order_items stock_movements; do
  bq load --replace --source_format=PARQUET "$PROJECT:thelook.$t" "data/bq_$t.parquet"
done
for t in fx_rates org_hier user_attributes bex_reference; do
  bq load --replace --source_format=PARQUET "$PROJECT:bw_lab.$t" "data/bq_$t.parquet"
done

bq query --project_id="$PROJECT" --use_legacy_sql=false "$(cat google/sql/02_bigquery_views.sql)"
echo "Loaded. Check: SELECT COUNT(*) FROM thelook.order_items  -> 62579"
