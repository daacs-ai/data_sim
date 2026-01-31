{{
  config(
    materialized='table',
  )
}}

select
    subscription_id,
    account_id,
    product_id,
    plan_type,
    seat_count,
    status,
    start_date,
    end_date,
    pricing_model
from {{ source('raw', 'subscription') }}
