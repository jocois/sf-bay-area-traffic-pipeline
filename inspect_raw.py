from pathlib import Path
import pandas as pd

# automatically find the newest Parquet file in data/raw
raw_dir = Path(__file__).resolve().parent / "data" / "raw"
latest_file = max(raw_dir.glob("*.parquet"))

df = pd.read_parquet(latest_file)

print(f"File: {latest_file.name}")
print(f"Total traffic events captured: {len(df)}\n")

print("--- Columns ---")
for col in df.columns:
    print(f"- {col} ({df[col].dtype})")

print("\n--- Sample Record (First Event) ---")
print(df.iloc[0])