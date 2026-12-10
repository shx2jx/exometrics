import json
import pandas as pd
import pytest

from src.extract import extract
from src.transform import transform, summarize
from src.load import load
from src.pipeline import run_pipeline


# small dataset with known values for testing
@pytest.fixture
def sample():
    return pd.DataFrame({
        "pl_name": ["Planet A", "Planet B", "Planet C"],
        "hostname": ["Star A", "Star B", "Star C"],
        "discoverymethod": ["Transit", "Transit", "Imaging"],
        "disc_year": [2020, 2021, 2022],
        "pl_orbper": [10, 20, 30],
        "pl_rade": [1.0, 2.0, 3.0],
        "pl_bmasse": [1.0, 8.0, 27.0],
        "pl_bmassprov": ["Mass", "Mass", "Mass"]
    })


def test_extract(sample, tmp_path):
    file = tmp_path / "planets.csv"
    sample.to_csv(file, index=False)

    df = extract(file)

    assert len(df) == 3
    assert "pl_name" in df.columns
    assert "pl_bmasse" in df.columns
    assert df.iloc[0]["pl_name"] == "Planet A"


def test_missing_columns(tmp_path):
    file = tmp_path / "bad.csv"
    file.write_text("pl_name\nPlanet A\n")

    with pytest.raises(ValueError, match="Missing columns"):
        extract(file)


def test_physics(sample):
    df = transform(sample)

    # Planet A has the same mass and radius as Earth
    planet = df.iloc[0]

    assert planet["density_g_cm3"] == pytest.approx(5.51, abs=0.01)
    assert planet["gravity_m_s2"] == pytest.approx(9.82, abs=0.01)
    assert planet["escape_velocity_km_s"] == pytest.approx(11.19, abs=0.01)

    # Planet B has 8 Earth masses and 2 Earth radii
    planet_b = df.iloc[1]

    assert planet_b["density_g_cm3"] == pytest.approx(5.51, abs=0.01)
    assert planet_b["gravity_m_s2"] == pytest.approx(19.64, abs=0.01)


def test_duplicates(sample):
    df = pd.concat([sample, sample.iloc[[0]]], ignore_index=True)

    # add a record without a planet name
    extra = sample.iloc[[1]].copy()
    extra["pl_name"] = ""

    df = pd.concat([df, extra], ignore_index=True)

    clean = transform(df)

    assert len(clean) == 3
    assert clean["pl_name"].duplicated().sum() == 0
    assert clean["pl_name"].notna().all()


def test_invalid_measurements(sample):
    sample.loc[0, "pl_rade"] = -1
    sample.loc[1, "pl_bmasse"] = None

    clean = transform(sample)

    assert len(clean) == 3
    assert pd.isna(clean.loc[0, "pl_rade"])
    assert pd.isna(clean.loc[1, "pl_bmasse"])
    assert pd.isna(clean.loc[0, "density_g_cm3"])
    assert pd.isna(clean.loc[1, "gravity_m_s2"])
    assert pd.notna(clean.loc[2, "density_g_cm3"])


def test_mass_provenance(sample):
    sample.loc[0, "pl_bmassprov"] = "Msini"
    sample.loc[1, "pl_bmassprov"] = "M-R relationship"

    clean = transform(sample)

    assert clean.loc[0, "mass_type"] == "minimum_mass"
    assert pd.isna(clean.loc[0, "density_g_cm3"])
    assert pd.isna(clean.loc[0, "gravity_m_s2"])
    assert pd.isna(clean.loc[0, "escape_velocity_km_s"])

    assert clean.loc[1, "mass_type"] == "model_estimate"
    assert pd.notna(clean.loc[1, "density_g_cm3"])


def test_summary(sample):
    clean = transform(sample)
    summary = summarize(clean)

    transit = summary[
        summary["discoverymethod"] == "Transit"
    ].iloc[0]

    assert len(summary) == 2
    assert summary["planet_count"].sum() == 3
    assert transit["planet_count"] == 2
    assert transit["median_mass"] == 4.5
    assert transit["median_radius"] == 1.5
    assert transit["density_count"] == 2

    assert summary["percentage"].sum() == pytest.approx(
        100, abs=0.01
    )


def test_load(sample, tmp_path):
    clean = transform(sample)
    summary = summarize(clean)

    load(clean, summary, tmp_path)

    planets_file = tmp_path / "cleaned_planets.csv"
    summary_file = tmp_path / "discovery_summary.csv"

    assert planets_file.exists()
    assert summary_file.exists()

    planets = pd.read_csv(planets_file)
    stats = pd.read_csv(summary_file)

    assert len(planets) == 3
    assert len(stats) == 2
    assert planets.iloc[0]["pl_name"] == "Planet A"

    assert planets.iloc[0]["density_g_cm3"] == pytest.approx(
        5.51, abs=0.01
    )


def test_full_pipeline(sample, tmp_path):
    input_file = tmp_path / "input.csv"
    output_dir = tmp_path / "output"

    sample.to_csv(input_file, index=False)

    metrics = run_pipeline(input_file, output_dir)

    assert metrics["records_read"] == 3
    assert metrics["records_written"] == 3
    assert metrics["records_rejected"] == 0
    assert metrics["properties_calculated"] == 3
    assert metrics["elapsed_seconds"] >= 0

    assert (output_dir / "cleaned_planets.csv").exists()
    assert (output_dir / "discovery_summary.csv").exists()
    assert (output_dir / "metrics.json").exists()

    planets = pd.read_csv(output_dir / "cleaned_planets.csv")
    summary = pd.read_csv(output_dir / "discovery_summary.csv")

    assert len(planets) == 3
    assert summary["planet_count"].sum() == 3
    assert planets.iloc[0]["gravity_m_s2"] == pytest.approx(
        9.82, abs=0.01
    )

    with open(output_dir / "metrics.json") as file:
        saved_metrics = json.load(file)

    assert saved_metrics == metrics
