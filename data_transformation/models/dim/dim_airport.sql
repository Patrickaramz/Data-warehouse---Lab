-- både svenska flygplatser och från/till-flygplatser
-- wikipedia saknar en del (t.ex. KRN, RNB) -> swedavias namn som fallback för namn och city

with
    src_flights as (select * from {{ ref('src_flights') }}),
    src_airports as (select * from {{ ref('src_airports') }}),

    flight_airports as (
        select airport_iata, null as swedavia_name from src_flights
        union all
        select other_airport_iata, other_airport_name from src_flights
    )

select
    {{ dbt_utils.generate_surrogate_key(['f.airport_iata']) }} as airport_id,
    f.airport_iata,
    coalesce(max(a.airport_name), max(f.swedavia_name)) as airport_name,
    coalesce(max(a.city), max(f.swedavia_name)) as city
from flight_airports f
left join src_airports a on f.airport_iata = a.airport_iata
where f.airport_iata is not null
group by f.airport_iata
