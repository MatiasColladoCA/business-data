{{ config(materialized='view') }}

with raw_products as (
    select * from {{ source('bronze', 'olist_products_dataset') }}
),
translations as (
    select * from {{ source('bronze', 'product_category_name_translation') }}
)

select
    p.product_id,
    coalesce(t.product_category_name_english, p.product_category_name, 'Unknown') as product_category_name,
    p.product_name_lenght::integer as product_name_length,
    p.product_description_lenght::integer as product_description_length,
    p.product_photos_qty::integer as product_photos_qty,
    p.product_weight_g::numeric as product_weight_g,
    p.product_length_cm::numeric as product_length_cm,
    p.product_height_cm::numeric as product_height_cm,
    p.product_width_cm::numeric as product_width_cm
from raw_products p
left join translations t on p.product_category_name = t.product_category_name
