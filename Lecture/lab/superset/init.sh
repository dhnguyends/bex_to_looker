#!/bin/bash
# First-start initialisation: metadata DB, admin user, roles, and the DuckDB connection.
set -e

superset db upgrade
superset fab create-admin \
    --username admin --firstname Lab --lastname Admin \
    --email admin@lab.local --password "${ADMIN_PASSWORD:-admin}" || true
superset init

# Register the lab database (read-only, so you can still open it from the DuckDB CLI in another tool)
superset set-database-uri \
    --database_name "BW Lab (DuckDB)" \
    --uri "duckdb:////app/lab/lab.duckdb?access_mode=read_only" || true

echo "Superset lab initialised. Open http://localhost:8088 (or your SUPERSET_PORT) - login admin / ${ADMIN_PASSWORD:-admin}"
