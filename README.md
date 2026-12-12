# Flight Punctuality Analytics

Proof of concept för att analysera förseningar för ankomster och avgångar på svenska flygplatser. Datan går att dela upp per flygplats, flygbolag och datum. Ett flyg räknas som försenat om det är mer än 15 minuter efter planerad tid.

## Stack

- dlt för att hämta data från Swedavia FlightInfo API och Wikipedia
- Snowflake som datalager
- dbt core för transformering
- Dagster för orkestrering
- Streamlit för dashboarden

## Dataflöde

```text
Swedavia API ─┐
Wikipedia    ─┴─> dlt ─> Snowflake staging ─> dbt ─> warehouse (dim/fct) ─> marts ─> Streamlit
                   └──────────────── Dagster (schedule + sensor) ────────────────┘
```

1. dlt hämtar ankomster och avgångar för de senaste tre dagarna (idag inräknat) från Swedavias flygplatser, samt flygbolag och flygplatser från Wikipedia. Datan laddas till `staging` i Snowflake.
2. dbt rensar datan i `src`, bygger dimensioner och faktatabell i `warehouse` och en mart i `marts` som dashboarden använder.
3. Dagster kör dlt varje dag kl. 06:00 UTC. När Swedavia-datan har laddats startar en sensor dbt.
4. Streamlit läser från `marts` och visar nyckeltal, grafer och en filtrerbar tabell.

## Datamodell

![Flight punctuality star schema](docs/flight_punctuality_model.png)

Modellen är gjord i dbdiagram, koden finns i [docs/flight_punctuality.dbml](docs/flight_punctuality.dbml).

## Mappstruktur

```text
├── data_extract_load/      # dlt-skript (swedavia.py, wikipedia.py) och EDA-notebook
├── data_transformation/    # dbt-projekt (src -> dim/fct -> mart)
├── orchestration/          # Dagster (definitions.py)
├── dashboard/              # Streamlit-app och koppling till Snowflake
├── worksheets_snowflake/   # SQL för databas, roller och servicekonton
└── docs/                   # datamodell
```

## Snowflake och behörigheter

Varje verktyg har ett eget servicekonto med nyckelinloggning och en roll som bara har de rättigheter som behövs.

| Servicekonto | Roll | Används av | Behörighet |
|---|---|---|---|
| `extract_loader` | `flight_dlt_writer` | dlt | Skriva i `staging` |
| `transformer` | `flight_dbt_transformer` | dbt | Läsa `staging`, bygga i `warehouse` och `marts` |
| `reporter` | `flight_reader` | Streamlit | Läsa `marts` |

## Köra projektet

### 1. Installera

```bash
git clone <https://github.com/Patrickaramz/Data-warehouse---Lab>
cd flight-punctuality-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Skapa nyckelpar

Kör kommandona i Git Bash (openssl följer med Git för Windows) och spara nycklarna utanför projektmappen.

```bash
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
```

### 3. Snowflake

Kör SQL-filerna i `worksheets_snowflake/` i Snowsight i den här ordningen:

1. `setup_database.sql`
2. `setup_roles.sql`
3. `setup_service_acc_dlt.sql`, `setup_service_acc_dbt.sql` och `setup_service_acc_reporter.sql`

Byt ut platshållaren för den publika nyckeln mot innehållet i `rsa_key.pub`, utan raderna `BEGIN` och `END`.

### 4. Hemligheter

- dlt: kopiera `data_extract_load/.dlt/secrets.toml.example` till `secrets.toml` och fyll i Swedavia-nyckeln och Snowflake-uppgifterna.
- dbt: skapa `~/.dbt/profiles.yml` (på Windows `C:\Users\<användare>\.dbt\profiles.yml`) med profilen `data_transformation`, användaren `transformer` och sökvägen till `rsa_key.p8`.
- Streamlit: kopiera `.env.example` till `.env` och fyll i uppgifterna för `reporter`.

### 5. Köra pipelinen

Med Dagster:

```bash
cd data_transformation
dbt deps
cd ..
dagster dev -f "<fullständig sökväg>\orchestration\definitions.py"
```

Öppna `http://localhost:3000`, klicka på Materialize all och slå på schedule och sensor under Automation.

Sökvägen till `definitions.py` måste vara fullständig. dlt-skripten byter arbetsmapp till `data_extract_load/` för att hitta `secrets.toml`, och då hittar Dagster inte filen med en relativ sökväg.

Utan Dagster:

```bash
python data_extract_load/swedavia.py
python data_extract_load/wikipedia.py
cd data_transformation
dbt deps
dbt build
```

### 6. Dashboard

Från projektroten:

```bash
streamlit run dashboard/dashboard.py
```

## dbt-dokumentation

```bash
cd data_transformation
dbt docs generate
dbt docs serve
```