select f.order_id, d.date_day, f.shipped_date
from {{ ref('fact_sales') }} f
join {{ ref('dim_date') }} d
    on d.date_key = f.order_date_key
where f.shipped_date < d.date_day
