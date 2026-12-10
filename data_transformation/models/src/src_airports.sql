-- första raden är en notis och vissa koder är typ BSL/MLH/EAP, så bara 3 bokstäver

with stg_airports as (select * from {{ source('flights', 'stg_wikipedia_airports') }})

select
    iata_code as airport_iata,
    airport as airport_name,
    location as city
from stg_airports
where regexp_like(iata_code, '^[A-Z]{3}$')
qualify row_number() over (
    partition by iata_code
    order by source_table_index::int, source_row_index::int
) = 1
