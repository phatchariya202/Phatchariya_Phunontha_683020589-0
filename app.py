from pathlib import Path

import duckdb
import streamlit as st

DATABASE_PATH = Path(__file__).resolve().parent / "northwind.duckdb"

st.set_page_config(page_title="Warehouse layer tables")
st.title("Tables in warehouse layers")

if not DATABASE_PATH.is_file():
    st.error(f"ไม่พบไฟล์ฐานข้อมูล warehouse: {DATABASE_PATH.name}")
    st.stop()

connection = duckdb.connect(str(DATABASE_PATH), read_only=True)
try:
    table_names = [
        row[0]
        for row in connection.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema IN ('raw', 'staging', 'warehouse')
              AND table_type = 'BASE TABLE'
            ORDER BY table_schema, table_name
            """
        ).fetchall()
    ]
finally:
    connection.close()

if not table_names:
    st.info("ไม่พบ table ใน raw, staging หรือ warehouse")
else:
    st.table(
        {"Table name": table_names},
        alt="รายชื่อ table ใน raw, staging และ warehouse",
    )
