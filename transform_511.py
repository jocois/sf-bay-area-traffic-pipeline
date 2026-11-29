from pathlib import Path
import pandas as pd

# 1. Define Bronze (raw) and Silver (processed) folders
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load and combine all raw Parquet snapshots
raw_files = list(RAW_DIR.glob("511_traffic_events_*parquet"))
if not raw_files:
    raise FileNotFoundError(f"No raw parquet files found in {RAW_DIR}")

df = pd.concat([pd.read_parquet(f) for f in raw_files], ignore_index=True)
print(f"Total raw rows loaded across {len(raw_files)} file(s): {len(df)}")

# 3. Remove duplicate: leep only the most recent snapshot of each unique incident 'id'
if "id" in df.columns:
    df = df.sort_values("_ingested_at").drop_duplicates(
        subset=["id"], keep="last"
    )

# 4. Unpack the nested 'roads' array into clean flat columns
if "roads" in df.columns:
    df = df.explode("roads").reset_index(drop=True)
    roads_flat = pd.json_normalize(df["roads"]).add_prefix("road_")
    df = pd.concat([df.drop(columns=["roads"]), roads_flat], axis=1)

# 5. Convert timestamps to Bay Area local time (America/Los Angeles)
for col in ["created", "updated", "_ingested_at"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert(
            "America/Los_Angeles"
        )

# 6. Select clean, analytics-ready columns
desired_cols = [
    "id",
    "event_type",
    "status",
    "severity",
    "headline",
    "road_name",
    "road_direction",
    "road_from",
    "road_to",
    "created",
    "updated",
    "ingested_at",
]

clean_cols = [c for c in desired_cols if c in df.columns]
df_clean = df[clean_cols]

# 7. Save the Silver table
output_file = PROCESSED_DIR / "511_traffic_events_clean.parquet"
df_clean.to_parquet(
    output_file, engine="pyarrow", compression="snappy", index=False
)

print(f"Saved {len(df_clean)} clean rows to: {output_file}")
print(df_clean.head(5))
