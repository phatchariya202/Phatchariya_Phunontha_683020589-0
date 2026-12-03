with sales_lines as (

    select
        source_system,
        order_detail_id,
        order_id,
        product_id,
        quantity,
        unit_price,
        discount
    from {{ ref('stg_order_details') }}

    union all

    select
        source_system,
        order_detail_id,
        order_id,
        product_id,
        quantity,
        unit_price,
        discount
    from {{ ref('stg_legacy_order_details') }}

)

select
    sales_lines.source_system,
    sales_lines.order_detail_id,
    sales_lines.order_id,
    products.product_key,
    sales_lines.quantity,
    sales_lines.unit_price,
    sales_lines.discount,
    sales_lines.quantity * sales_lines.unit_price * (1 - sales_lines.discount) as net_amount
from sales_lines
inner join {{ ref('dim_product') }} as products
    on sales_lines.product_id = products.product_id