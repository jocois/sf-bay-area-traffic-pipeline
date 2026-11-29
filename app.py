from pathlib import Path
import duckdb
import streamlit as st

st.set_page_config(page_title="SF Bay Area Traffic", layout="wide")
st.title("SF Bay Area Real-Time Traffic Pipeline")

parquet_path = str(
    Path(__file__).resolve().parent
    / "data"
    / "processed"
    / "511_traffic_events_clean.parquet"
)

df = duckdb.execute("SELECT * FROM read_parquet(?)", [parquet_path]).df()

# Top KPI Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Active & Logged Incidents", len(df))
col2.metric("Highways Affected", df["road_name"].nunique())
# Check for whichever timestamp column exists in your cleaned Parquet file
time_col = next(
    (c for c in ["_ingested_at", "updated", "created"] if c in df.columns),
    None,
)
last_updated = (
    str(df[time_col].max())[:19] if (time_col and not df.empty) else "N/A"
)

col3.metric("Last Updated (PT)", last_updated)


# Bar Chart of Top Highways
st.subheader("Top Bay Are Corridors by Incident Count")
top_roads = df["road_name"].value_counts().head(10)
st.bar_chart(top_roads)

# Searchable Data Table
st.subheader("Latest Traffic Incidents")
st.dataframe(df, use_container_width=True)
