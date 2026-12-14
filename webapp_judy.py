import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="คลังข้อมูล Northwind", layout="wide")
DB_PATH = "northwind.duckdb"


def query(sql: str) -> pd.DataFrame:
    with duckdb.connect(DB_PATH, read_only=True) as con:
        return con.execute(sql).df()


st.header(
    "Hello World: This is my first streamlit app: "
    ':color[Miss Phatchariya Phunontha Id 683020589-0]'
    '{foreground="#0B2D5C" background="#FFFFFF"}'
)
st.subheader("คลังข้อมูล Northwind")

tables = query("""
    select table_schema as schema,
           table_name   as "table",
           table_type   as type
    from information_schema.tables
    where table_schema in ('raw', 'staging', 'warehouse', 'main_staging', 'main_warehouse')
    order by table_schema, table_name
""")

rows_list = []
cols_list = []
for schema, table in zip(tables["schema"], tables["table"]):
    n = query(f'select count(*) as n from "{schema}"."{table}"')["n"].iloc[0]
    c = len(query(f'describe "{schema}"."{table}"'))
    rows_list.append(int(n))
    cols_list.append(int(c))

tables["rows"] = rows_list
tables["columns"] = cols_list
tables["schema"] = tables["schema"].str.replace("main_", "", regex=False)

schema_summary = (
    tables.groupby("schema")
    .agg(table_count=("table", "size"), row_count=("rows", "sum"))
    .reindex(["raw", "staging", "warehouse"], fill_value=0)
)
st.caption(f"ทั้งหมด {len(tables)} ตาราง")
for column, schema in zip(st.columns(3), ["raw", "staging", "warehouse"]):
    with column:
        st.markdown(f"### {int(schema_summary.loc[schema, 'table_count'])} ตาราง")
        st.caption(f"schema {schema}")

st.dataframe(
    tables,
    hide_index=True,
    width="stretch",
    height="content",
    row_height=24,
    alt="รายชื่อตารางพร้อม schema, type, จำนวนแถว และจำนวนคอลัมน์",
)