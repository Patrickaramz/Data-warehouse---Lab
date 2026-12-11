# data_transformation

dbt projekt som bygger stjärnschemat från staging.

- `src/` rensar rådata från dlt (ephemeral)
- `dim/` och `fct/` byggs i schemat warehouse
- `mart/` byggs i schemat marts och används av Streamlit

Körs med `dbt build` från den här mappen.   