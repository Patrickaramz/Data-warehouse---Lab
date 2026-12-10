from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Any

import dlt
import pandas as pd
import requests

# Tömmer staging_staging-schemat som dlt skapar när den körs via Dagster
dlt.config["load.truncate_staging_dataset"] = True

AIRLINES_URL = "https://en.wikipedia.org/wiki/List_of_airline_codes"
AIRPORTS_URL = "https://en.wikipedia.org/wiki/List_of_international_airports_by_country"

# Wikipedia blockerar anrop utan User-Agent
HEADERS = {
    "User-Agent": "FlightPunctualityAnalytics/1.0 (student data engineering project)"
}


def _clean_col_name(col: Any) -> str:
    # Gör om kolumnnamn till snake_case
    name = str(col).strip().lower()
    for ch in (" ", "/", "-", "(", ")"):
        name = name.replace(ch, "_")
    while "__" in name:
        name = name.replace("__", "_")
    return name.strip("_")


def _fetch_html(url: str) -> str:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return response.text


@dlt.resource(name="wikipedia_airlines", write_disposition="replace")
def wikipedia_airlines_resource():
    html = _fetch_html(AIRLINES_URL)
    tables = pd.read_html(io.StringIO(html))
    print(f"Hittade {len(tables)} tabeller på List_of_airline_codes")

    for table_idx, df in enumerate(tables):
        df.columns = [_clean_col_name(c) for c in df.columns]

        # Hoppa över tabeller utan flygbolag
        if "airline" not in df.columns and "iata" not in df.columns:
            continue

        for row_idx, row in df.iterrows():
            record = row.to_dict()
            record["source_table_index"] = table_idx
            record["source_row_index"] = row_idx
            yield {
                k: (None if pd.isna(v) else str(v).strip())
                for k, v in record.items()
            }


@dlt.resource(name="wikipedia_airports", write_disposition="replace")
def wikipedia_airports_resource():
    html = _fetch_html(AIRPORTS_URL)
    tables = pd.read_html(io.StringIO(html))
    print(f"Hittade {len(tables)} tabeller på List_of_international_airports_by_country")

    for table_idx, df in enumerate(tables):
        df.columns = [_clean_col_name(c) for c in df.columns]
        for row_idx, row in df.iterrows():
            record = row.to_dict()
            record["source_table_index"] = table_idx
            record["source_row_index"] = row_idx
            yield {
                k: (None if pd.isna(v) else str(v).strip())
                for k, v in record.items()
            }


# Dagster fungerar bara med dlt source, inte dlt resource
@dlt.source
def wikipedia_source():
    return [
        wikipedia_airlines_resource(),
        wikipedia_airports_resource(),
    ]


def run_pipeline() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="wikipedia_reference",
        destination="snowflake",
        dataset_name="staging",
    )
    load_info = pipeline.run(wikipedia_source())
    print(load_info)


if __name__ == "__main__":
    # dlt letar efter .dlt/secrets.toml i mappen som skriptet körs från
    os.chdir(Path(__file__).parent)
    run_pipeline()
