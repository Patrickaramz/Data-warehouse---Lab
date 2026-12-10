-- en rad per ankomst/avgång
-- SCH/SEQ har inte gått än och CAN är inställt -> ingen försening (null)

with
    src_flights as (select * from {{ ref('src_flights') }}),

    flights as (
        select
            *,
            case
                when status <> 'CAN' and actual_time is not null
                    then datediff('minute', scheduled_time, actual_time)
            end as delay_minutes
        from src_flights
    )

select
    {{ dbt_utils.generate_surrogate_key(['flight_number', 'departure_date_utc', 'airport_iata', 'direction']) }} as flight_id,
    {{ dbt_utils.generate_surrogate_key(['airport_iata']) }} as airport_id,
    {{ dbt_utils.generate_surrogate_key(['other_airport_iata']) }} as other_airport_id,
    {{ dbt_utils.generate_surrogate_key(['airline_iata']) }} as airline_id,
    {{ dbt_utils.generate_surrogate_key(['flight_date']) }} as date_id,
    flight_number,
    direction,
    status,
    scheduled_time,
    case when status <> 'CAN' then actual_time end as actual_time,
    delay_minutes,
    delay_minutes > 15 as is_delayed
from flights
