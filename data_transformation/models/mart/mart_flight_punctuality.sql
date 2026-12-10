-- för streamlit
-- null i is_delayed/delay_minutes = SCH/SEQ/CAN, använd count(is_delayed) och avg() så de inte räknas

with
    fct_flights as (select * from {{ ref('fct_flights') }}),
    dim_airport as (select * from {{ ref('dim_airport') }}),
    dim_airline as (select * from {{ ref('dim_airline') }}),
    dim_date as (select * from {{ ref('dim_date') }})

select
    f.flight_id,
    d.flight_date,
    d.year,
    d.month,
    d.day,
    a.airport_iata,
    a.airport_name,
    o.airport_iata as other_airport_iata,
    o.airport_name as other_airport_name,
    l.airline_iata,
    l.airline_name,
    l.country as airline_country,
    f.flight_number,
    f.direction,
    f.status,
    f.scheduled_time,
    f.actual_time,
    f.delay_minutes,
    f.is_delayed
from fct_flights f
left join dim_airport a on f.airport_id = a.airport_id
left join dim_airport o on f.other_airport_id = o.airport_id
left join dim_airline l on f.airline_id = l.airline_id
left join dim_date d on f.date_id = d.date_id
