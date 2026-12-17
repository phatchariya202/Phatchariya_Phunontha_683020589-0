
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  select f.order_id, d.date_day, f.shipped_date
from "northwind"."main_warehouse"."fact_sales" f
join "northwind"."main_warehouse"."dim_date" d
    on d.date_key = f.order_date_key
where f.shipped_date < d.date_day
  
  
      
    ) dbt_internal_test