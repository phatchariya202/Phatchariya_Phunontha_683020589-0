select
    id         as suppliers,
    company    as supplier_company,
    state_province,
    country_region
from {{ source('raw', 'suppliers') }}