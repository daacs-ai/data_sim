{{
  config(
    materialized='table',
  )
}}

select
    user_id,
    account_id,
    role,
    activation_status,
    created_at,
    last_active
from {{ source('raw', 'user') }}
