import pandas as pd


def extract(file_path):
    df = pd.read_csv(file_path)

    # columns needed for the pipeline
    required = [
        "pl_name",
        "hostname",
        "discoverymethod",
        "disc_year",
        "pl_orbper",
        "pl_rade",
        "pl_bmasse",
        "pl_bmassprov"
    ]

    # check for missing columns
    missing = []

    for col in required:
        if col not in df.columns:
            missing.append(col)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return df
