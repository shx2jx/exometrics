import pandas as pd
import numpy as np


def transform(df):
    df = df.copy()

    # clean up planet names and remove duplicates
    df["pl_name"] = df["pl_name"].astype("string").str.strip()
    df["pl_name"] = df["pl_name"].replace("", pd.NA)

    df = df.dropna(subset=["pl_name"])
    df = df.drop_duplicates(subset=["pl_name"])

    # convert numerical columns
    numeric_cols = [
        "disc_year",
        "pl_orbper",
        "pl_rade",
        "pl_bmasse",
        "pl_orbsmax",
        "pl_eqt",
        "st_teff",
        "st_rad",
        "st_mass"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].replace([np.inf, -np.inf], np.nan)

    # negative or zero physical measurements are invalid
    for col in numeric_cols:
        if col in df.columns and col != "disc_year":
            df.loc[df[col] <= 0, col] = np.nan

    # fill in missing discovery methods
    df["discoverymethod"] = df["discoverymethod"].fillna("Unknown")

    # convert mass and radius to SI units
    earth_mass = 5.9722e24
    earth_radius = 6.371e6
    G = 6.67430e-11

    df["mass_kg"] = df["pl_bmasse"] * earth_mass
    df["radius_m"] = df["pl_rade"] * earth_radius

    # keep track of where the mass estimate came from
    mass_types = {
        "Mass": "mass",
        "M-R relationship": "model_estimate",
        "Msini": "minimum_mass",
        "Msin(i)/sin(i)": "inclination_corrected"
    }

    df["mass_type"] = df["pl_bmassprov"].map(mass_types)
    df["mass_type"] = df["mass_type"].fillna("unknown")

    # only calculate properties when mass and radius are usable
    valid = (
        df["mass_kg"].notna()
        & df["radius_m"].notna()
        & df["mass_type"].isin([
            "mass",
            "model_estimate",
            "inclination_corrected"
        ])
    )

    mass = df.loc[valid, "mass_kg"]
    radius = df.loc[valid, "radius_m"]

    # density in g/cm^3
    volume = (4 / 3) * np.pi * radius**3
    df["density_g_cm3"] = np.nan
    df.loc[valid, "density_g_cm3"] = mass / volume / 1000

    # gravity in m/s^2
    df["gravity_m_s2"] = np.nan
    df.loc[valid, "gravity_m_s2"] = G * mass / radius**2

    # escape velocity in km/s
    df["escape_velocity_km_s"] = np.nan
    df.loc[valid, "escape_velocity_km_s"] = np.sqrt(
        2 * G * mass / radius
    ) / 1000

    return df.reset_index(drop=True)

def summarize(df):
    # group planets by how they were discovered
    summary = df.groupby("discoverymethod").agg(
        planet_count=("pl_name", "count"),
        first_discovery=("disc_year", "min"),
        latest_discovery=("disc_year", "max"),
        median_mass=("pl_bmasse", "median"),
        median_radius=("pl_rade", "median"),
        median_period=("pl_orbper", "median"),
        median_density=("density_g_cm3", "median"),
        median_gravity=("gravity_m_s2", "median"),
        median_escape_velocity=("escape_velocity_km_s", "median"),
        density_count=("density_g_cm3", "count")
    )

    summary = summary.reset_index()

    # percentage of planets discovered by each method
    summary["percentage"] = (
        summary["planet_count"] / len(df) * 100
    )

    summary = summary.sort_values(
        "planet_count", ascending=False
    )

    return summary.round(3).reset_index(drop=True)
