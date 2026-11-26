{{ config(materialized='view') }}

with raw_customers as (
    select * from {{ source('bronze', 'olist_customers_dataset') }}
)

select
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    trim(lower(customer_city)) as customer_city,
    upper(trim(customer_state)) as customer_state
from raw_customers
