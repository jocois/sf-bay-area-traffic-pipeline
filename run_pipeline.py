from datetime import datetime
import subprocess
import sys
import time

# Run every 15 minutes (900 seconds) = 4 requests/hour
POLL_INTERVAL_SECONDS = 900


def run_step(script_name: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running {script_name}...")
    subprocess.run([sys.executable, script_name], check=True)


if __name__ == "__main__":
    print(
        "Starting automated 511 Bay Area trafic pipeline (Press Ctrl+C to"
        " stop)..."
    )
    while True:
        try:
            run_step("511BayAreaTrafficAPI.py") # 1. Bronze: Pull raw API data
            run_step(
                "transform_511.py"
            ) # 2. Silver: Clean & duplicate to Parquet
            print(
                "Cycle compelte. Waiting"
                f" {POLL_INTERVAL_SECONDS // 60} minutes..\n"
            )
            time.sleep(POLL_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nPipeline stopped manually.")
            break
        except subprocess.CalledProcessError as e:
            print(f"Step failed: {e}. Retryting enxt cycle...")
            time.sleep(60)
