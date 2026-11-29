# SF Bay Area Real-Time Traffic Data Pipeline

An end-to-end local data engineering pipeline that ingests live highway incident data from the **511 SF Bay Open Data API**, processes it using a Medallion (**Bronze -> Silver -> Gold**) architecture, and serves an interactive **Streamlit** monitoring dashboard powered by **DuckDB**.

## Architecture
`511 REST API` ➔ `Python Ingestion (Bronze Parquet)` ➔ `Pandas Cleaning & Deduplication (Silver Parquet)` ➔ `DuckDB SQL` ➔ `Streamlit Dashboard`

## Key Engineering Highlights
- **Resilient Ingestion (`511BayAreaTrafficAPI.py`):** Handles UTF-8 BOM response encoding, enforces rate-limit safety (60 req/hr cap), and stores immutable timestamped Parquet snapshots (`pyarrow` + `snappy`).
- **Schema Normalization & Deduplication (`transform_511.py`):** Unpacks nested JSON arrays (`roads`), converts UTC timestamps to Bay Area local time (`America/Los_Angeles`), and deduplicates recurring highway incidents by event ID.
- **Zero-Server SQL & Visualization (`query_traffic.py`, `app.py`):** Queries Parquet files directly using DuckDB SQL and visualizes active corridor bottlenecks in Streamlit.

## Quickstart
1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the root directory with your free 511 API token:
   ```text
   API_511_KEY=your_511_token_here
   ```
3. Run the pipeline and launch the dashboard:
   ```bash
   python 511BayAreaTrafficAPI.py
   python transform_511.py
   streamlit run app.py
   ```


<img width="3010" height="1748" alt="image" src="https://github.com/user-attachments/assets/a4d2687d-a300-4499-a91e-bc52f2a49e62" />
