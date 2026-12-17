
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  with source_total as (
    select sum(quantity * unit_price * (1 - discount)) as amount
    from (
        select quantity, unit_price, discount
        from "northwind"."raw"."order_details"
        union all
        select quantity, unit_price, discount
        from "northwind"."raw"."legacy_order_details"
    )
),

dw_total as (
    select sum(net_amount) as amount
    from "northwind"."main_warehouse"."fact_sales"
)

select
    s.amount as source_amount,
    d.amount as dw_amount
from source_total s
cross join dw_total d
where abs(s.amount - d.amount) > 0.01
  
  
      
    ) dbt_internal_test