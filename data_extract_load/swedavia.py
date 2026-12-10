from datetime import date, timedelta
import json
import os
from pathlib import Path
import time
import dlt
import requests

# Tömmer staging_staging-schemat som dlt skapar när den körs via Dagster
dlt.config["load.truncate_staging_dataset"] = True

BASE_URL = "https://api.swedavia.se/flightinfo/v2"

SWEDAVIA_AIRPORTS = [
    "ARN",
    "BMA",
    "GOT",
    "MMX",
    "LLA",
    "UME",
    "OSD",
    "VBY",
    "RNB",
    "KRN",
]


def _get_target_dates(reference_date: date | None = None, days: int = 3) -> list[str]:
    # Returnerar de senaste dagarna inklusive idag
    end_date = reference_date or date.today()
    start_date = end_date - timedelta(days=days - 1)
    return [
        (start_date + timedelta(days=offset)).isoformat()
        for offset in range(days)
    ]


def _get_flights(
    airport_iata: str,
    direction: str,
    flight_date: str,
    api_key: str,
) -> list[dict]:
    url = f"{BASE_URL}/{airport_iata}/{direction}/{flight_date}"
    headers = {
        "Ocp-Apim-Subscription-Key": api_key,
        "accept": "application/json",
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    payload = json.loads(response.content.decode("utf8"))

    # Svaret kan vara en lista eller ett objekt
    if isinstance(payload, list):
        flights = payload
    elif isinstance(payload, dict):
        flights = payload.get("flights") or payload.get("data") or []
    else:
        flights = []

    # Spara vilken flygplats, riktning och dag flyget hämtades för
    return [
        {
            **flight,
            "requested_airport_iata": airport_iata,
            "direction": direction,
            "requested_date": flight_date,
        }
        for flight in flights
        if isinstance(flight, dict)
    ]


@dlt.resource(table_name="swedavia_flights", write_disposition="replace")
def swedavia_flights_resource(
    api_key: str,
    airports: list[str] | None = None,
    days: int = 3,
    reference_date: date | None = None,
    pause_seconds: float = 0.2,
):
    target_airports = airports or SWEDAVIA_AIRPORTS
    target_dates = _get_target_dates(reference_date=reference_date, days=days)

    for airport in target_airports:
        for direction in ("arrivals", "departures"):
            for flight_date in target_dates:
                flights = _get_flights(
                    airport_iata=airport,
                    direction=direction,
                    flight_date=flight_date,
                    api_key=api_key,
                )
                for flight in flights:
                    yield flight
                if pause_seconds > 0:
                    time.sleep(pause_seconds)


# Dagster fungerar bara med dlt source, inte dlt resource
# api_key hämtas automatiskt från [sources.swedavia] i .dlt/secrets.toml
@dlt.source
def swedavia_source(
    api_key: str = dlt.secrets.value,
    days: int = 3,
):
    return swedavia_flights_resource(api_key=api_key, days=days)


def run_pipeline() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="swedavia_flights",
        destination="snowflake",
        dataset_name="staging",
    )
    load_info = pipeline.run(swedavia_source())
    print(load_info)


if __name__ == "__main__":
    # dlt letar efter .dlt/secrets.toml i mappen som skriptet körs från
    os.chdir(Path(__file__).parent)
    run_pipeline()
