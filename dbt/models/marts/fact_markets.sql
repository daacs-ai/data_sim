{{
  config(
    materialized='table',
  )
}}

select
    market_id,
    segment,
    industry,
    region
from {{ source('raw', 'market') }}
