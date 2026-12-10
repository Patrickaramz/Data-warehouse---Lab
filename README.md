# Flight Punctuality Analytics

Proof of concept (PoC) för analys av punktlighet och förseningar vid ankomster och avgångar på svenska flygplatser (per flygplats, flygbolag och datum).

## Stack
- **Ingestion:** dlt (Swedavia FlightInfo API + Wikipedia)
- **Warehouse & Access Control:** Snowflake
- **Transformation:** dbt core
- **Orchestration:** Dagster
- **Visualization:** Streamlit

![Flight punctuality star schema](docs/flight_punctuality_model.png)