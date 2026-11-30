
  
  create view "northwind"."main_staging"."stg_suppliers__dbt_tmp" as (
    select
    id        as suppliers,
    company   as supplier_company,
    state_province,
    country_region
from "northwind"."raw"."suppliers"
  );
