{{
  config(
    materialized='table',
  )
}}

select
    revenue_id,
    subscription_id,
    account_id,
    amount,
    revenue_type,
    event_date
from {{ source('raw', 'revenue') }}
