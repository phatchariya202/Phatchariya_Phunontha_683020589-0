

select source_system, order_id,
       quantity, unit_price
from "northwind"."main_warehouse"."fact_sales"
where quantity <= 0