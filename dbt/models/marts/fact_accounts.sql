{{
  config(
    materialized='table',
  )
}}

select
    account_id,
    market_id,
    account_type,
    company_size,
    lifecycle_stage,
    start_date,
    churn_date
from {{ source('raw', 'account') }}
