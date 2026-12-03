
    

    create  table
      "northwind"."main_warehouse"."dim_date__dbt_tmp"
  
    
    as (
      with recursive date_spine as (
    select cast('2003-01-01' as date) as full_date
    union all
    select cast(full_date + interval '1 day' as date)
    from date_spine
    where full_date < cast('2006-12-31' as date)
)

select
    cast(
        extract(year from full_date) * 10000
        + extract(month from full_date) * 100
        + extract(day from full_date)
        as integer
    )                                           as date_key,
    full_date,
    cast(extract(year from full_date) as integer)       as year,
    cast(extract(quarter from full_date) as integer)    as quarter,
    cast(extract(month from full_date) as integer)      as month,
    cast(extract(day from full_date) as integer)        as day,
    cast(extract(dow from full_date) as integer)        as day_of_week,
    case
        when extract(dow from full_date) in (0, 6) then true
        else false
    end                                         as is_weekend,
    current_timestamp                           as insertion_timestamp
from date_spine
order by full_date
    );
    
  