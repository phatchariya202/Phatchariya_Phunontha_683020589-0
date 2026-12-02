select
    id        as supplier_id,
    company   as supplier_company,
    state_province,
    country_region
from {{ source('raw', 'suppliers') }}