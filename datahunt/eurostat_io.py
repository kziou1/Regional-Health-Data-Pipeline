import io
import json
import pandas as pd
from datahunt.fetch import fetch

# Eurostat Endpoints
EUROSTAT_JSONSTAT_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
EUROSTAT_SDMX_URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/"


def jsonstat_to_df(js: dict) -> pd.DataFrame:
    """Flatten a Eurostat JSON-stat 2.0 dataset into a tidy (long) DataFrame."""
    ids, sizes = js["id"], js["size"]
    codes = []
    for d in ids:
        idx = js["dimension"][d]["category"]["index"]
        codes.append(idx if isinstance(idx, list) else sorted(idx, key=idx.get))

    values = js["value"]
    items = values.items() if isinstance(values, dict) else enumerate(values)
    rows = []

    for k, v in items:
        k, coord = int(k), []
        for n in reversed(sizes):
            coord.append(k % n)
            k //= n
        coord.reverse()
        rows.append([codes[j][i] for j, i in enumerate(coord)] + [v])

    return pd.DataFrame(rows, columns=ids + ["value"])


def fetch_hospital_beds_sdmx(start_year: int = 2015) -> pd.DataFrame:
    """
    Fetch regional hospital beds (hlth_rs_bdsrg) using the SDMX 2.1 API.
    Routes through fetch.py to cache the raw CSV and generate provenance.
    """
    # SDMX Key structure for hlth_rs_bdsrg is freq.unit.facility.geo
    # "A.P_HTHAB.HBEDT." means Annual, Per 100k inhabitants, Total Beds, all geographies
    key = "A.P_HTHAB.HBEDT."
    url = f"{EUROSTAT_SDMX_URL}hlth_rs_bdsrg/{key}"

    cached_path = fetch(
        url=url,
        params={"format": "SDMX-CSV", "startPeriod": str(start_year)},
        licence="CC BY 4.0 (Eurostat)"
    )

    # Read the cached raw string directly into a Pandas DataFrame
    raw_csv_text = cached_path.read_text(encoding="utf-8")
    df = pd.read_csv(io.StringIO(raw_csv_text))

    # Standardize column names so it matches the tidy format downstream
    df = df.rename(columns={"TIME_PERIOD": "time", "OBS_VALUE": "value"})
    return df[["geo", "time", "value"]].dropna()


def fetch_causes_of_death_jsonstat(start_year: int = 2015) -> pd.DataFrame:
    """
    Fetch regional causes of death (hlth_cd_asdr2) using the JSON-stat API.
    Routes through fetch.py to cache the raw binary and generate provenance.
    """
    params = {
        "sex": "T",  # Total (males and females)
        "age": "TOTAL",  # All ages
        "icd10": "A-R_V-Y",  # All causes of death
        "sinceTimePeriod": str(start_year),
        "lang": "EN"
    }

    cached_path = fetch(
        url=f"{EUROSTAT_JSONSTAT_URL}hlth_cd_asdr2",
        params=params,
        licence="CC BY 4.0 (Eurostat)"
    )

    raw_data = json.loads(cached_path.read_bytes())
    return jsonstat_to_df(raw_data)


if __name__ == "__main__":
    print("Fetching Hospital Beds via SDMX API...")
    df_beds = fetch_hospital_beds_sdmx()
    print(df_beds.head())

    print("\nFetching Causes of Death via JSON-stat API...")
    df_deaths = fetch_causes_of_death_jsonstat()
    print(df_deaths.head())