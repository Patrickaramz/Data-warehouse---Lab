-- tar bort DEL (borttagna flyg, har ingen faktisk tid) och SWD (Swedavias testbolag)

with stg_flights as (select * from {{ source('flights', 'stg_swedavia_flights') }})

select
    flight_id as flight_number,
    flight_leg_identifier__flight_departure_date_utc as departure_date_utc,
    requested_airport_iata as airport_iata,
    case
        when direction = 'arrivals' then flight_leg_identifier__departure_airport_iata
        else flight_leg_identifier__arrival_airport_iata
    end as other_airport_iata,
    case
        when direction = 'arrivals' then departure_airport_english
        else arrival_airport_english
    end as other_airport_name,
    case
        when direction = 'arrivals' then 'arrival'
        else 'departure'
    end as direction,
    airline_operator__iata as airline_iata,
    airline_operator__icao as airline_icao,
    airline_operator__name as airline_name,
    location_and_status__flight_leg_status as status,
    coalesce(arrival_time__scheduled_utc, departure_time__scheduled_utc) as scheduled_time,
    coalesce(arrival_time__actual_utc, departure_time__actual_utc) as actual_time,
    requested_date::date as flight_date
from stg_flights
where location_and_status__flight_leg_status <> 'DEL'
    and airline_operator__iata <> 'SWD'
