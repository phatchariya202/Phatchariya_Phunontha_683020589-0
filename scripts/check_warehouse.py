"""Validate warehouse row counts, keys, and sales totals against raw sources."""

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "northwind.duckdb"

EXPECTED_COUNTS = {
    "dim_customer": 29,
    "dim_employee": 9,
    "dim_product": 45,
    "dim_shipper": 4,
    "dim_date": 1461,
    "fact_sales": 2213,
}
EXPECTED_FACT_COUNTS = {"current": 58, "legacy": 2155}
EXPECTED_SOURCE_TOTALS = {"current": 68137.00, "legacy": 874560.65}
TOLERANCE = 0.005


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    con = duckdb.connect(str(DB_PATH), read_only=True)
    failures = 0

    warehouse_schemas = [
        row[0]
        for row in con.execute(
            """
            select distinct table_schema
            from information_schema.tables
            where table_name = 'dim_customer'
              and table_schema like '%warehouse'
            """
        ).fetchall()
    ]
    if len(warehouse_schemas) != 1:
        con.close()
        raise RuntimeError(
            "Expected one dbt warehouse schema containing dim_customer; "
            f"found {warehouse_schemas}"
        )
    warehouse = f'"{warehouse_schemas[0]}"'

    def check(label: str, passed: bool, actual: object, expected: object) -> None:
        nonlocal failures
        print(f"{'PASS' if passed else 'FAIL'} {label}: {actual} (expected {expected})")
        if not passed:
            failures += 1

    for table, expected_count in EXPECTED_COUNTS.items():
        actual_count = con.execute(
            f"select count(*) from {warehouse}.\"{table}\""
        ).fetchone()[0]
        check(f"{table} row count", actual_count == expected_count, actual_count, expected_count)

    for source_system, expected_count in EXPECTED_FACT_COUNTS.items():
        actual_count = con.execute(
            f"""
            select count(*) from {warehouse}."fact_sales"
            where source_system = ?
            """,
            [source_system],
        ).fetchone()[0]
        check(
            f"fact_sales {source_system} row count",
            actual_count == expected_count,
            actual_count,
            expected_count,
        )

    for table, key in (
        ("dim_customer", "customer_key"),
        ("dim_customer", "customer_id"),
        ("dim_employee", "employee_key"),
        ("dim_employee", "employee_id"),
        ("dim_product", "product_key"),
        ("dim_product", "product_id"),
        ("dim_shipper", "shipper_key"),
        ("dim_date", "date_key"),
    ):
        duplicates, nulls = con.execute(
            f"""
            select
                count(*) - count(distinct "{key}"),
                count(*) filter (where "{key}" is null)
            from {warehouse}."{table}"
            """
        ).fetchone()
        check(f"{table}.{key} unique", duplicates == 0, duplicates, 0)
        check(f"{table}.{key} not null", nulls == 0, nulls, 0)

    unknown_shipper = con.execute(
        f"""
        select count(*) from {warehouse}."dim_shipper"
        where shipper_key = 0 and shipper_company = 'Unknown'
        """
    ).fetchone()[0]
    check("Unknown shipper row", unknown_shipper == 1, unknown_shipper, 1)

    date_range = con.execute(
        f"""
        select min(full_date), max(full_date), count(distinct full_date)
        from {warehouse}."dim_date"
        """
    ).fetchone()
    expected_date_range = ("2003-01-01", "2006-12-31", 1461)
    actual_date_range = (str(date_range[0]), str(date_range[1]), date_range[2])
    check(
        "dim_date coverage",
        actual_date_range == expected_date_range,
        actual_date_range,
        expected_date_range,
    )

    fact_null_keys = con.execute(
        f"""
        select count(*) from {warehouse}."fact_sales"
        where order_date_key is null
           or customer_key is null
           or employee_key is null
           or product_key is null
           or shipper_key is null
        """
    ).fetchone()[0]
    check("fact_sales non-null dimension keys", fact_null_keys == 0, fact_null_keys, 0)

    duplicate_grains = con.execute(
        f"""
        select count(*) from (
            select source_system, order_id, product_key
            from {warehouse}."fact_sales"
            group by source_system, order_id, product_key
            having count(*) > 1
        )
        """
    ).fetchone()[0]
    check("fact_sales grain uniqueness", duplicate_grains == 0, duplicate_grains, 0)

    raw_totals = {
        "current": con.execute(
            """
            select sum(quantity * unit_price * (1 - discount))
            from raw.order_details
            """
        ).fetchone()[0],
        "legacy": con.execute(
            """
            select sum(quantity * unit_price * (1 - discount))
            from raw.legacy_order_details
            """
        ).fetchone()[0],
    }
    for source_system, expected_total in EXPECTED_SOURCE_TOTALS.items():
        actual_total = con.execute(
            f"""
            select sum(net_amount) from {warehouse}."fact_sales"
            where source_system = ?
            """,
            [source_system],
        ).fetchone()[0]
        source_total = raw_totals[source_system]
        check(
            f"{source_system} total matches raw",
            abs(actual_total - source_total) < TOLERANCE,
            round(actual_total, 2),
            round(source_total, 2),
        )
        check(
            f"{source_system} expected total",
            abs(actual_total - expected_total) < TOLERANCE,
            round(actual_total, 2),
            f"{expected_total:.2f}",
        )

    con.close()
    if failures:
        print(f"\n{failures} warehouse check(s) failed.")
        sys.exit(1)
    print("\nAll warehouse checks passed.")


if __name__ == "__main__":
    main()
