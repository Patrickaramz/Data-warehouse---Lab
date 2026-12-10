-- matchar på ICAO, IATA är inte unikt på wikipedia (SK finns två gånger)

with stg_airlines as (select * from {{ source('flights', 'stg_wikipedia_airlines') }})

select
    icao as airline_icao,
    airline as airline_name,
    country_region as country
from stg_airlines
where regexp_like(icao, '^[A-Z]{3}$')
qualify row_number() over (partition by icao order by source_row_index::int) = 1
