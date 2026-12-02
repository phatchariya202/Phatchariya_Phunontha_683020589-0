# Northwind Data Warehouse

Load the two source systems, build the staging and warehouse models, and check
the results:

```bash
python scripts/load_raw.py
dbt build --profiles-dir .
python scripts/check_warehouse.py
```

The warehouse is built in `northwind.duckdb`. `dbt build` runs the model tests;
the check script validates expected row counts, dimension keys, and sales
totals against the raw source tables.
