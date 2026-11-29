
import json
import os
import pandas as pd
import pyarrow
import requests as requests

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

API_KEY = os.getenv("API_511_KEY")
if not API_KEY:
    raise ValueError(
        f"API_511_KEY is missing! Check that {env_path} exists and contains"
        " API_511_KEY=your_token"
    )

RAW_DIR = Path("data/raw")

# dic storing the config for each available 511 traffic endpoint
ENDPOINTS = {
    "traffic_events": {
        "url": "https://api.511.org/traffic/events",
        "params": {"api_key": API_KEY, "format": "json"},
        "record_key": (
            "events"
        ),  # top-level JSON key holding the list of incidents
    },
    "wzdx": {
        "url": "https://511.org",
        # includeAllDefinedEnums=true ensures 'both' directions aren't converted to 'undefined'
        "params": {"api_key": API_KEY, "includeAllDefinedEnums": "true"},
        "record_key": (
            "features"
        ),  # GeoJSON responses wrap records inside a 'features' list
    },
    "toll_programs": {
        "url": "https://511.org",
        "params": {"api_key": API_KEY, "format": "json"},
        "record_key": (
            None  # set to None until you inspect the raw toll JSON structure
        ),
    },

}


def fetch_511_to_parquet(
    feed_name: str, config: dict, output_dir: Path
) -> Path:
    """Fetches data from a 511 API endpoint, flattens the JSON, and saves it as a Parquet file."""
    # Create the 'data/raw' folder (and any missing parent folders) if it doesn't already exist.
    output_dir.mkdir(parents=True, exist_ok=True)

    # send a http GET request to the 511 API with query parameters and a 20-sec timeout
    response = requests.get(config["url"], params=config["params"], timeout=20)

    # immediately stop execution and raise an error if the API returns a bad status code
    response.raise_for_status()

    # --decode & parse JSON--
    # 511 APIs include a hidden Bye Order Mark (BOM) character at the start of responses
    # decoding raw bytes with 'utf-8-sig' strips character so json.loads() doesn't crash
    clean_text = response.content.decode("utf-8-sig")
    payload = json.loads(clean_text)

    # --extract and flatten records--
    # check if the JSON is wrapped in a dictionary key (like {"events": [...]}) and extract just the list of records
    record_key = config.get("record_key")
    if record_key and isinstance(payload, dict) and record_key in payload:
        records = payload[record_key]
    elif isinstance(payload, list):
        records = payload
    else:
        # wrap single-object response in a list so pandas can convert into a 1-row table
        records = [payload]

    # convert the list of JSON objects into a flat 2 DF (nested keys become 'parent.child' columns)
    df = pd.json_normalize(records)

    # add utc timestamp column to know each batch of raw data was pulled
    df["_ingested_at"] = datetime.now(timezone.utc)

    # ---save as parquet---
    # generate a sortable UTC timestamp string
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    file_path = output_dir / f"511_{feed_name}_{timestamp}.parquet"

    # write DF to disk in compressed Parquet format using PyArrow
    df.to_parquet(file_path, engine="pyarrow", compression="snappy", index=False)

    # return the path of newly created file for logging or downstream pipeline steps
    return file_path

    # only run this execution block when the script is called directly (not when imported by another file)
if __name__ == "__main__":
    # safety check to remind you to set API token before making a network call
    if API_KEY == "API_511_KEY":
        raise ValueError(
            "Please set 511 API key in the API_511_KEY environment"
            "variable."
        )

    # run the ingestion function for 'traffic_events' and catch HTTP/rate-limit errors
    try:
        saved_path = fetch_511_to_parquet(
            "traffic_events", ENDPOINTS["traffic_events"], RAW_DIR
        )
        print(f"Successfully saved raw data to: {saved_path}")
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error (verify your API key or 60 req/hr rate limit): {e}")
