{{
  config(
    materialized='table',
  )
}}

-- Time spine for MetricFlow semantic layer (DAY granularity)
select toDate('2020-01-01') + number as date_day
from numbers(toUInt32(toDate('2030-01-01') - toDate('2020-01-01')))
