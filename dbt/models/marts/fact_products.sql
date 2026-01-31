{{
  config(
    materialized='table',
  )
}}

select
    product_id,
    product_name,
    category
from {{ source('raw', 'product') }}
