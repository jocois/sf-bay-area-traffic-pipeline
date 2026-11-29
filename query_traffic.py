from pathlib import Path
import duckdb

clean_parquet = (
    Path(__file__).resolve().parent
    / "data"
    / "processed"
    / "511_traffic_events_clean.parquet"
)

# Query the Parquet file directly using SQL-no server setup required
query = f"""
SELECT
    road_name,
    event_type,
    severity,
    COUNT(*) AS incident_count
FROM '{clean_parquet}'
WHERE road_name IS NOT NULL
GROUP BY road_name, event_type, severity
ORDER BY incident_count DESC
LIMIT 10;
"""

result = duckdb.sql(query).df()
print(result)
