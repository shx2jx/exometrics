# ExoMetrics

A containerized ETL pipeline for processing and analyzing
exoplanet data from the NASA Exoplanet Archive.

## Overview

ExoMetrics combines data engineering and astrophysics to
transform raw exoplanet observations into a cleaned dataset
with additional physical properties and discovery statistics.

The project uses Python, Pandas, NumPy, Docker, and pytest.
The entire pipeline can be executed inside a Docker container
without installing Python or its dependencies on the host.

## Data Source

The data comes from the NASA Exoplanet Archive's Planetary
Systems Composite Parameters table (pscomppars).

https://exoplanetarchive.ipac.caltech.edu/

The repository includes two fixed datasets:

- `data/exoplanets.csv`: 6,476 exoplanets
- `data/sample.csv`: 10 exoplanets for reproducible testing

The sample dataset is a subset of the full dataset. Both
are included in the Docker image, so an internet connection
or NASA account is not required when running the pipeline.

Additional source information is available in
[data/SOURCE.md](data/SOURCE.md).

## Architecture

![ExoMetrics Architecture](assets/architecture.svg)

The pipeline consists of three main stages.

### Extract

- Reads the input CSV using Pandas
- Validates required columns
- Raises an error if required columns are missing

### Transform

- Removes duplicate records and missing planet names
- Converts numerical fields to appropriate data types
- Handles invalid and missing physical measurements
- Converts planetary mass and radius into SI units
- Tracks the provenance of planetary mass estimates
- Calculates density, surface gravity, and escape velocity
- Groups planets by discovery method
- Calculates median properties and discovery percentages

### Load

- Saves cleaned planetary data as a CSV
- Saves discovery method statistics as a CSV
- Records pipeline execution metrics as JSON
- Uses a Docker bind mount for persistent host storage

Additional design notes are available in
[assets/design-notes.md](assets/design-notes.md).

## Physical Calculations

The pipeline calculates three additional planetary properties
using the reported mass and radius.

| Property | Equation | Output unit |
|---|---|---|
| Density | M / ((4/3) * pi * R^3) | g/cm^3 |
| Surface gravity | G * M / R^2 | m/s^2 |
| Escape velocity | sqrt(2 * G * M / R) | km/s |

Mass and radius are converted from Earth units into SI units
before these calculations are performed.

The gravitational constant used is 6.67430e-11 in SI units.

## Requirements

- Docker
- Git
- A terminal supporting Bash commands

No host Python installation is required for Docker execution.

## Build the Docker Image

Clone the repository:

```bash
git clone https://github.com/shx2jx/exometrics.git
cd exometrics
```

Build the image:

```bash
docker build -t exometrics:1.0.0 .
```

## Run the Sample Pipeline

```bash
mkdir -p results/docker-sample

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -v "$PWD/results/docker-sample:/app/output" \
    exometrics:1.0.0
```

The default command processes the fixed sample dataset.

The generated files are saved in `results/docker-sample/`
and remain available after the container exits.

Expected results:

| Metric | Value |
|---|---:|
| Records read | 10 |
| Records rejected | 0 |
| Records written | 10 |
| Discovery methods | 2 |
| Properties calculated | 2 |
| Properties unavailable | 8 |

Reference output files are included in
[results/sample/](results/sample/).

## Run the Full Dataset

```bash
mkdir -p results/docker-full

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -v "$PWD/results/docker-full:/app/output" \
    exometrics:1.0.0 \
    python -m src.pipeline \
    --input data/exoplanets.csv \
    --output /app/output
```

## Configuration

The pipeline supports two command-line arguments:

| Argument | Description |
|---|---|
| --input | Path to the input CSV file |
| --output | Directory where output files are saved |

The Docker image runs the sample dataset by default.
The full dataset can be selected by overriding the
container command as shown above.

No API keys, credentials, or environment variables
are required.

## Output Files

| File | Description |
|---|---|
| cleaned_planets.csv | Cleaned records and calculated physical properties |
| discovery_summary.csv | Aggregated statistics by discovery method |
| metrics.json | Record counts and execution time |

Reference outputs from the full dataset are available
in the `output/` directory.

## Automated Testing

Run all tests inside Docker:

```bash
docker run --rm exometrics:1.0.0 python -m pytest tests/ -v
```

The project includes nine automated tests covering:

1. CSV extraction
2. Missing required columns
3. Physical property calculations
4. Duplicate record handling
5. Invalid measurement handling
6. Mass provenance
7. Discovery method aggregation
8. Output file creation
9. End-to-end pipeline execution

All nine tests passed both locally and inside Docker.

Docker test results are available in
[results/docker-tests.txt](results/docker-tests.txt).

## Results

The full dataset was successfully processed inside Docker.

| Metric | Result |
|---|---:|
| Records read | 6,476 |
| Records rejected | 0 |
| Records written | 6,476 |
| Discovery methods | 11 |
| Properties calculated | 5,509 |
| Properties unavailable | 967 |
| Pipeline execution time | 0.18769 seconds |

Execution time represents one observed run and may vary
depending on hardware and system resources.

### Discovery Method Analysis

| Discovery method | Planets | Percentage |
|---|---:|---:|
| Transit | 4,801 | 74.135% |
| Radial Velocity | 1,206 | 18.623% |
| Microlensing | 296 | 4.571% |
| Imaging | 99 | 1.529% |
| Other methods | 74 | Approximately 1.14% |

Transit is the most common discovery method in the dataset.
Different detection methods also tend to identify planets
with different physical and orbital characteristics.

These differences partly reflect observational selection
effects rather than the true distribution of planets
throughout the galaxy.

## Limitations

Not every exoplanet has usable mass and radius information.

Some reported masses are estimated using mass-radius
relationships rather than independently measured.
Physical properties calculated from these estimates should
therefore be interpreted with caution.

Minimum-mass values are retained in the cleaned dataset
but excluded from the additional physical calculations.

The discovery method statistics include both measured
and estimated values and are intended as descriptive
statistics rather than definitive astrophysical conclusions.

The pipeline uses a fixed dataset snapshot to ensure
reproducibility rather than downloading live data
during every execution.

## Project Structure

```text
exometrics/
├── assets/
│   ├── architecture.svg
│   └── design-notes.md
├── data/
│   ├── exoplanets.csv
│   ├── sample.csv
│   └── SOURCE.md
├── output/
├── results/
├── src/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py
├── tests/
│   └── test_pipeline.py
├── Dockerfile
├── requirements.txt
├── LICENSE
└── README.md
```

## Credits

Developed by Prabhav Panda for DS 2022 at the
University of Virginia, Fall 2026.

This research has made use of the NASA Exoplanet Archive,
which is operated by the California Institute of Technology,
under contract with the National Aeronautics and Space
Administration under the Exoplanet Exploration Program.

Python libraries used:

- Pandas
- NumPy
- pytest

## License

The project source code is distributed under the MIT License.
The original astronomical data remains subject to its
source's applicable terms and attribution requirements.

See [LICENSE](LICENSE) for details.

## Published Docker Image

ExoMetrics is available through GitHub Container Registry.

Image: `ghcr.io/shx2jx/exometrics:1.0.0`

The published image can be downloaded and executed without
cloning the repository or building the Docker image locally.

```bash
mkdir -p exometrics-output

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -v "$PWD/exometrics-output:/app/output" \
    ghcr.io/shx2jx/exometrics:1.0.0
```

The command processes the fixed sample dataset and saves
the generated CSV files and JSON metrics to the
`exometrics-output/` directory.

To process the full dataset:

```bash
docker run --rm \
    --user "$(id -u):$(id -g)" \
    -v "$PWD/exometrics-output:/app/output" \
    ghcr.io/shx2jx/exometrics:1.0.0 \
    python -m src.pipeline \
    --input data/exoplanets.csv \
    --output /app/output
```

To run the automated tests using the published image:

```bash
docker run --rm ghcr.io/shx2jx/exometrics:1.0.0 \
    python -m pytest tests/ -v
```

Publishing and execution evidence is available in
[results/ghcr-push.txt](results/ghcr-push.txt) and
[results/ghcr-run.txt](results/ghcr-run.txt).

### Cross-Platform Reproducibility

Local and AWS-generated discovery summaries are identical.
The cleaned planetary datasets are numerically equivalent
within a relative and absolute tolerance of 1e-12.

Minor floating-point differences can occur across hardware
platforms without affecting the scientific results.

[Reproducibility verification](results/cloud/evidence/reproducibility.txt)


### AWS Execution Screenshots

**EC2 Instance**

![EC2 Instance](results/cloud/screenshots/ec2-instance.png)

**Successful Cloud Pipeline Execution**

![Cloud Execution](results/cloud/screenshots/cloud-run.png)

**Cloud Automated Testing**

![Cloud Tests](results/cloud/screenshots/cloud-tests.png)

