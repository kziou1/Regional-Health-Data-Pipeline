import pytest
import requests
import eurostat
from datahunt.eurostat_io import (
    fetch_hospital_beds_sdmx,
    fetch_causes_of_death_jsonstat,
    jsonstat_to_df,
    EUROSTAT_JSONSTAT_URL
)

def test_hospital_beds_cross_validation():
    test_year = 2020
    df_pkg = fetch_hospital_beds_sdmx(start_year=test_year)
    val_pkg = df_pkg.loc[(df_pkg['geo'] == 'AT') & (df_pkg['time'] == test_year), 'value'].values[0]
    
    params = {"unit": "P_HTHAB", "facility": "HBEDT", "sinceTimePeriod": str(test_year)}
    r = requests.get(f"{EUROSTAT_JSONSTAT_URL}hlth_rs_bdsrg", params=params)
    df_json = jsonstat_to_df(r.json())
    val_json = df_json.loc[(df_json['geo'] == 'AT') & (df_json['time'].astype(int) == test_year), 'value'].values[0]
    
    assert float(val_pkg) == float(val_json), f"Beds mismatch: {val_pkg} vs {val_json}"

def test_causes_of_death_cross_validation():
    test_year = 2020
    df_json = fetch_causes_of_death_jsonstat(start_year=test_year)
    val_json = df_json.loc[(df_json['geo'] == 'AT') & (df_json['time'] == str(test_year)), 'value'].values[0]
    
    filters = {"sex": "T", "age": "TOTAL", "icd10": "A-R_V-Y", "startPeriod": test_year}
    df_pkg_wide = eurostat.get_data_df("hlth_cd_asdr2", filter_pars=filters)
    geo_col = [c for c in df_pkg_wide.columns if c.endswith("TIME_PERIOD")][0]
    val_pkg = df_pkg_wide.loc[df_pkg_wide[geo_col] == 'AT', str(test_year)].values[0]
    
    assert float(val_json) == float(val_pkg), f"Deaths mismatch: {val_json} vs {val_pkg}"

def test_jsonstat_decoder_logic():
    """R9 Requirement: Explicitly test the JSON-stat decoder using a 2x3 toy data cube."""
    toy_cube = {
        "id": ["geo", "time"], 
        "size": [2, 3],
        "dimension": {
            "geo": {"category": {"index": {"EL": 0, "DE": 1}}},
            "time": {"category": {"index": {"2021": 0, "2022": 1, "2023": 2}}}
        },
        "value": {"0": 14.7, "2": 11.1, "4": 3.1}
    }
    df = jsonstat_to_df(toy_cube)
    
    # The sparse dictionary only contains 3 explicit values, so the DataFrame should have 3 rows
    assert len(df) == 3
    
    val_el_2021 = df.loc[(df['geo'] == 'EL') & (df['time'] == '2021'), 'value'].values[0]
    assert float(val_el_2021) == 14.7