{{ config(materialized='table') }}

with orders as (
    select * from {{ ref('stg_orders') }}
),
order_items as (
    select * from {{ ref('stg_order_items') }}
),
products as (
    select * from {{ ref('stg_products') }}
),
customers as (
    select * from {{ ref('stg_customers') }}
)

select
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    -- Métricas de SLA y Lead Time Logístico
    extract(day from (o.order_delivered_customer_date - o.order_purchase_timestamp)) as lead_time_days,
    case 
        when o.order_delivered_customer_date <= o.order_estimated_delivery_date then true 
        when o.order_delivered_customer_date > o.order_estimated_delivery_date then false
        else null 
    end as is_delivered_on_time,
    -- Métricas comerciales y de producto
    i.order_item_id,
    i.product_id,
    p.product_category_name,
    i.seller_id,
    i.price,
    i.freight_value,
    (i.price + i.freight_value) as total_order_value
from orders o
join order_items i on o.order_id = i.order_id
left join products p on i.product_id = p.product_id
left join customers c on o.customer_id = c.customer_id
