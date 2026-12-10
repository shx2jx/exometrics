# Architecture Design Notes

## Original design

NASA exoplanet CSV -> Extract -> Transform -> Load -> CSV output

The original idea was to build a reproducible ETL pipeline
using a fixed NASA dataset and separate Python functions
for each stage.

## Final design

The implementation expanded on this idea by adding:

- A small fixed sample dataset for reproducibility
- Required column validation
- Duplicate and invalid measurement handling
- Mass provenance tracking
- Density, gravity, and escape velocity calculations
- Discovery method statistics
- JSON execution metrics
- Docker containerization
- Persistent output through a bind mount
- Nine automated tests

The final architecture is documented in architecture.svg.

These notes retrospectively summarize the design and
implementation process.
