from datetime import date, timedelta
import json
import os
from pathlib import Path
import time
import dlt
from dotenv import load_dotenv
import requests

BASE_URL = "https://api.swedavia.se/flightinfo/v2"

# Alla 10 flygplatser i Swedavias nätverk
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
    # Skapar datumlista (YYY_MM_DD)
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

    # Hanterar både om APIet svarar med en lista direkt eller ett objekt med "flights"
    if isinstance(payload, list):
        flights = payload
    elif isinstance(payload, dict):
        flights = payload.get("flights") or payload.get("data") or []
    else:
        flights = []

    # Lägger till metadata så vi vet vilken flygplats, riktning och dag anropet gällde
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


@dlt.resource(write_disposition="replace")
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
                # Kort paus mot API:et mellan anropen
                if pause_seconds > 0:
                    time.sleep(pause_seconds)


def run_pipeline(
    table_name: str = "swedavia_flights",
    airports: list[str] | None = None,
    days: int = 3,
    reference_date: date | None = None,
) -> None:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)

    api_key = os.getenv("SWEDAVIA_API_KEY")
    if not api_key:
        raise ValueError("SWEDAVIA_API_KEY saknas i .env.")

    # Laddar till FLIGHT_DB.STAGING med credentials från .dlt/secrets.toml
    pipeline = dlt.pipeline(
        pipeline_name="swedavia_flights",
        destination="snowflake",
        dataset_name="staging",
    )

    load_info = pipeline.run(
        swedavia_flights_resource(
            api_key=api_key,
            airports=airports,
            days=days,
            reference_date=reference_date,
        ),
        table_name=table_name,
    )
    print(load_info)


if __name__ == "__main__":
    working_directory = Path(__file__).parent
    os.chdir(working_directory)

    run_pipeline(table_name="swedavia_flights")
