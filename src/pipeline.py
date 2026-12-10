import argparse
import json
import time
from pathlib import Path

from src.extract import extract
from src.transform import transform, summarize
from src.load import load


def run_pipeline(input_file, output_dir):
    start = time.perf_counter()

    print("Starting ExoMetrics pipeline\n")

    # extract
    raw = extract(input_file)
    print(f"Extracted {len(raw)} records")

    # transform
    clean = transform(raw)
    summary = summarize(clean)
    print(f"Transformed {len(clean)} records")

    # load
    load(clean, summary, output_dir)

    calculated = int(clean["density_g_cm3"].notna().sum())

    # collect pipeline metrics
    metrics = {
        "records_read": len(raw),
        "records_rejected": len(raw) - len(clean),
        "records_written": len(clean),
        "discovery_methods": len(summary),
        "properties_calculated": calculated,
        "properties_unavailable": len(clean) - calculated,
        "elapsed_seconds": round(time.perf_counter() - start, 6)
    }

    metrics_file = Path(output_dir) / "metrics.json"

    with open(metrics_file, "w") as file:
        json.dump(metrics, file, indent=4)

    print("\nPipeline metrics:")
    print(json.dumps(metrics, indent=4))

    print("\nPipeline completed successfully")

    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="ExoMetrics ETL pipeline"
    )

    parser.add_argument(
        "--input",
        default="data/exoplanets.csv"
    )

    parser.add_argument(
        "--output",
        default="output"
    )

    args = parser.parse_args()

    run_pipeline(args.input, args.output)
