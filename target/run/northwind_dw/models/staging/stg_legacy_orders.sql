
  
  create view "northwind"."main_staging"."stg_legacy_orders__dbt_tmp" as (
    select
    'legacy' as source_system,
    cast(id as integer) as order_id,
    cast(employee_id as integer) as employee_id,
    cast(customer_id as integer) as customer_id,
    cast(nullif(trim(cast(order_date as varchar)), '') as date) as order_date,
    cast(nullif(trim(cast(shipped_date as varchar)), '') as date) as shipped_date,
    try_cast(nullif(trim(cast(shipper_id as varchar)), '') as integer) as shipper_id,
    ship_name,
    ship_address,
    ship_city,
    ship_state_province,
    ship_zip_postal_code,
    ship_country_region,
    cast(shipping_fee as decimal(18, 2)) as shipping_fee,
    cast(taxes as decimal(18, 2)) as taxes,
    payment_type,
    cast(nullif(trim(cast(paid_date as varchar)), '') as date) as paid_date,
    notes,
    cast(tax_rate as decimal(10, 4)) as tax_rate,
    try_cast(nullif(trim(cast(tax_status_id as varchar)), '') as integer) as tax_status_id,
    cast(status_id as integer) as order_status_id
from "northwind"."raw"."legacy_orders"
  );
