
    

    create  table
      "northwind"."main_warehouse"."fact_sales__dbt_tmp"
  
    
    as (
      with sales_lines as (
    select * from "northwind"."main_staging"."stg_order_details"
    union all
    select * from "northwind"."main_staging"."stg_legacy_order_details"
),

orders as (
    select * from "northwind"."main_staging"."stg_orders"
    union all
    select * from "northwind"."main_staging"."stg_legacy_orders"
)

select
    sales_lines.source_system,
    sales_lines.order_id,
    dates.date_key as order_date_key,
    customers.customer_key,
    employees.employee_key,
    products.product_key,
    coalesce(shippers.shipper_key, 0) as shipper_key,
    sales_lines.quantity,
    sales_lines.unit_price,
    sales_lines.discount,
    sales_lines.quantity * sales_lines.unit_price * (1 - sales_lines.discount) as net_amount,
    sales_lines.status_id,
    sales_lines.date_allocated,
    sales_lines.purchase_order_id,
    sales_lines.inventory_id,
    orders.shipped_date,
    orders.paid_date,
    current_timestamp as insertion_timestamp
from sales_lines
inner join orders
    on sales_lines.source_system = orders.source_system
    and sales_lines.order_id = orders.order_id
inner join "northwind"."main_warehouse"."dim_date" as dates
    on orders.order_date = dates.full_date
inner join "northwind"."main_warehouse"."dim_customer" as customers
    on orders.customer_id = customers.customer_id
inner join "northwind"."main_warehouse"."dim_employee" as employees
    on orders.employee_id = employees.employee_id
inner join "northwind"."main_warehouse"."dim_product" as products
    on sales_lines.product_id = products.product_id
left join "northwind"."main_warehouse"."dim_shipper" as shippers
    on orders.shipper_id = shippers.shipper_id
    );
    
  