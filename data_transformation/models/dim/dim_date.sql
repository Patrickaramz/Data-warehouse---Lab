with src_flights as (select * from {{ ref('src_flights') }})

select distinct
    {{ dbt_utils.generate_surrogate_key(['flight_date']) }} as date_id,
    flight_date,
    year(flight_date) as year,
    month(flight_date) as month,
    day(flight_date) as day
from src_flights
