
  
  create view "northwind"."main_staging"."stg_legacy_order_details__dbt_tmp" as (
    select
    'legacy' as source_system,
    cast(id as integer) as order_detail_id,
    cast(order_id as integer) as order_id,
    cast(product_id as integer) as product_id,
    cast(quantity as integer) as quantity,
    cast(unit_price as decimal(18, 2)) as unit_price,
    cast(discount as decimal(10, 4)) as discount,
    cast(status_id as integer) as status_id,
    cast(nullif(trim(cast(date_allocated as varchar)), '') as date) as date_allocated,
    try_cast(nullif(trim(cast(purchase_order_id as varchar)), '') as integer) as purchase_order_id,
    try_cast(nullif(trim(cast(inventory_id as varchar)), '') as integer) as inventory_id
from "northwind"."raw"."legacy_order_details"
  );
