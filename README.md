# Exometrics
This is a containerized ETL pipeline for processing and analyzing exoplanet data from the NASA Exoplanet Archive.

The pipeline extracts astronomical data, cleans it, and validates planetary measurements and dimensions.  It also calculates physical properties and saves the processed data for further analysis.

## Technologies Used

-Python
-Pandas
-Numpy
-Docker
-Pytest

## Project Status

Currently in Development

## Architecture

![ExoMetrics Architecture](assets/architecture.svg)

ExoMetrics uses a fixed snapshot from the NASA Exoplanet Archive.
The extraction, transformation, and loading stages run inside a
Docker container. The generated CSV files and execution metrics
are saved to a mounted host directory so they remain available
after the container stops.

Automated tests can be executed separately using the same image.
