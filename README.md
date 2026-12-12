# DataHunt: Getting Data for Machine Learning

This repository contains an end-to-end data acquisition pipeline that finds, downloads, documents, cleans, and integrates public data from structured (Eurostat, WHO) and unstructured (PubMed) sources.

## Requirements

This project requires Python 3.11+. To install the required dependencies, run:

```bash
pip install -r requirements.txt
```

## Reproducing the Pipeline

This project is designed to run automatically from start to finish. To execute the entire pipeline—which includes fetching data (downloading it on the first run), cleaning, integrating, and training the baseline model—run the following command from the root of the repository:

```bash
python -m datahunt.run --track healthai
```

## Testing

To run the test suite (which includes the mandatory Eurostat JSON-stat and SDMX cross-validation tests), use `pytest`:

```bash
pytest tests/
```

## Project Structure

*   `data/raw/`: Cached raw API responses and JSON provenance sidecars (created on the first run, not included in the repository).
*   `data/processed/`: Final, ML-ready Parquet tables.
*   `datahunt/`: Core Python modules for fetching, parsing, and modeling.
*   `report/`: LaTeX source files for the final project report.

## Results

The final dataset has 254 region-year rows (NUTS-2 regions in Austria, Greece, France, Italy and Spain, 2018 to 2020). A Ridge Regression baseline, trained on 2018 and 2019 and tested on 2020, has an RMSE of 124.06 deaths per 100,000 inhabitants (95% interval: 68.89 to 187.48). Always predicting the training average gives 144.47.

The test set is a single year affected by COVID-19 and the interval is wide, so treat the results with caution. The numbers are from December 2026 and may change when the sources are updated.

This was a two-person course project by Kostandin Ziu and Dimosthenis Zempilas.
