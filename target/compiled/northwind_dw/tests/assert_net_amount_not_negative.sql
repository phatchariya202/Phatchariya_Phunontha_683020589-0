select source_system, order_id, net_amount
from "northwind"."main_warehouse"."fact_sales"
where net_amount < 0