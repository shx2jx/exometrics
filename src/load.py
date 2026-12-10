from pathlib import Path


def load(df, summary, output_dir):
    output_dir = Path(output_dir)

    # create the output folder if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    planets_file = output_dir / "cleaned_planets.csv"
    summary_file = output_dir / "discovery_summary.csv"

    # save both dataframes
    df.to_csv(planets_file, index=False)
    summary.to_csv(summary_file, index=False)

    print(f"Saved {len(df)} planets to {planets_file}")
    print(f"Saved {len(summary)} discovery methods to {summary_file}")
