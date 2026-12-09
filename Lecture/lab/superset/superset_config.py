# Superset configuration for the BEx -> Looker lab (local, single container, NOT for production)
import os

SECRET_KEY = os.environ.get("SUPERSET_SECRET_KEY", "lab-only-change-me-0123456789abcdef")

# Metadata DB: SQLite inside the container volume (fine for a lab)
SQLALCHEMY_DATABASE_URI = "sqlite:////app/superset_home/superset.db"

FEATURE_FLAGS = {
    # Jinja in SQL Lab and virtual datasets: the stand-in for LookML Liquid parameters (Exercise 8)
    "ENABLE_TEMPLATE_PROCESSING": True,
    # Dashboard cross-filtering and drill features (Exercise 12)
    "DASHBOARD_CROSS_FILTERS": True,
    "DRILL_TO_DETAIL": True,
    "DRILL_BY": True,
    # Role-based access on dashboards (Exercise 9)
    "DASHBOARD_RBAC": True,
}

# Allow file-based DuckDB URIs (Superset blocks some local-file dialects by default)
PREVENT_UNSAFE_DB_CONNECTIONS = False

# Lab convenience
WTF_CSRF_ENABLED = True
TALISMAN_ENABLED = False
ROW_LIMIT = 50000
