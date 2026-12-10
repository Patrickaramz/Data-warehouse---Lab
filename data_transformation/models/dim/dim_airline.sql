-- namn från swedavia, land från wikipedia

with
    src_flights as (select * from {{ ref('src_flights') }}),
    src_airlines as (select * from {{ ref('src_airlines') }})

select
    {{ dbt_utils.generate_surrogate_key(['f.airline_iata']) }} as airline_id,
    f.airline_iata,
    max(f.airline_name) as airline_name,
    max(a.country) as country
from src_flights f
left join src_airlines a on f.airline_icao = a.airline_icao
group by f.airline_iata
