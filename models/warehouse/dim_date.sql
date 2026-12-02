with dates as (
    select cast(date_value as date) as full_date
    from generate_series(
        date '2003-01-01',
        date '2006-12-31',
        interval '1 day'
    ) as calendar(date_value)
)

select
    cast(strftime(full_date, '%Y%m%d') as integer) as date_key,
    full_date,
    year(full_date) as year,
    quarter(full_date) as quarter,
    month(full_date) as month,
    day(full_date) as day,
    monthname(full_date) as month_name,
    dayname(full_date) as day_name,
    current_timestamp as insertion_timestamp
from dates
