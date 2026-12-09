# Apache Superset + DuckDB driver + the lab database baked in.
# Build context = the lab/ folder:   docker compose -f superset/docker-compose.yml up -d --build
# Verified with Superset 6.1.0 and 5.0.0
ARG SUPERSET_VERSION=6.1.0
FROM apache/superset:${SUPERSET_VERSION}

USER root
# Superset 4.1+ images use a virtualenv in /app/.venv managed by uv; older images use the system pip.
RUN if [ -x /app/.venv/bin/python ]; then \
        . /app/.venv/bin/activate && (uv pip install --no-cache duckdb duckdb-engine || pip install --no-cache-dir duckdb duckdb-engine); \
    else \
        pip install --no-cache-dir duckdb duckdb-engine; \
    fi

# Build the lab database INSIDE the image with the image's own duckdb version
# (DuckDB files written by a newer DuckDB cannot be opened by an older one).
COPY sql/00_build_lab.sql /app/lab/00_build_lab.sql
COPY superset/superset_config.py /app/pythonpath/superset_config.py
COPY superset/init.sh /app/lab/init.sh
RUN PY=python; [ -x /app/.venv/bin/python ] && PY=/app/.venv/bin/python; \
    $PY -c "import duckdb; c = duckdb.connect('/app/lab/lab.duckdb'); c.execute(open('/app/lab/00_build_lab.sql', encoding='utf-8-sig').read()); c.close()" \
 && sed -i 's/\r$//' /app/lab/init.sh && chmod +x /app/lab/init.sh \
 && chown -R superset /app/lab

USER superset
