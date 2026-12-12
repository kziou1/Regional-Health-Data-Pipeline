# Datasheet for DataHunt: HealthAI Dataset

This dataset was compiled for the ECE 461 Machine Learning programming project (DataHunt) to analyze regional health infrastructure and mortality rates in Europe.

## 1. Motivation
The dataset was created to serve as an ML-ready tabular dataset for predicting NUTS-2 regional mortality rates based on hospital bed capacity, macro-level life expectancy and hospital bed capacity and national life expectancy. It was created by undergraduate engineering students at the University of Thessaly. The data is aggregated from free, public sources (Eurostat, WHO, NCBI) for educational purposes.

## 2. Composition
Each instance represents a specific NUTS-2 European region in a specific year. In total 254 processed instances, covering 2018 to 2020. It is a subset of European regions successfully joined across Eurostat and WHO mappings (AT, EL, FR, IT, ES). All data is aggregated at the national or regional level and PubMed abstracts contain general medical research text and no personal information.

## 3. Collection Process
* *Eurostat:* Is pulled via the SDMX 2.1 API (hospital beds) and the JSON-stat API (causes of death).
* *WHO:* Is pulled via the Global Health Observatory OData API.
* *PubMed:* Is pulled via the NCBI E-utilities API using `esearch` and `efetch`.
The data was collected on October 2026. Eurostat and WHO data are openly licensed (CC BY 4.0). PubMed abstracts may be copyrighted and are not redistributed.

## 4. Preprocessing/Cleaning/Labeling
There was preprocessing/cleaning/labeling done on the data. 
  * Missing country prefixes were dropped.
  * WHO data suffered from a Cartesian explosion due to demographic splits (Male/Female/Both). Only the rows for both sexes were kept.
  * National and NUTS-1 rows were removed, keeping only NUTS-2 regions.
  * Unstructured PubMed XML abstracts were parsed, concatenated and transformed into 10 TF-IDF numerical features.
The complete pipeline is available in the `datahunt/clean.py` script.

## 5. Uses
The dataset was used to train a baseline Ridge Regression model predicting mortality rates, utilizing a time-based train/test split (pre-2020 vs post-2020). It should not be used for epidemiological or clinical decision-making, as the features are highly aggregated macro-indicators.

## 6. Distribution
The dataset was used for an internal educational project and will not be distributed to third parties. The code to generate the dataset is hosted in a project repository. The raw `.bin` payloads are cached locally.

## 7. Maintenance
The dataset is a static snapshot for a university milestone and will not be actively maintained.