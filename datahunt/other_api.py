import json
import pandas as pd
from datahunt.fetch import fetch

# WHO Global Health Observatory OData API base URL
GHO_ODATA_URL = "https://ghoapi.azureedge.net/api/"

def fetch_who_life_expectancy():
    """
    Fetch national life expectancy data from WHO GHO.
    Indicator: WHOSIS_000001 (Life expectancy at birth)
    Routes through fetch.py to cache the raw payload and generate provenance.
    """
    indicator_code = "WHOSIS_000001"
    
    # Securely fetch and cache the data
    cached_path = fetch(
        url=f"{GHO_ODATA_URL}{indicator_code}",
        licence="CC BY 4.0 (WHO GHO)"
    )
    
    # Read the cached raw binary and parse the JSON
    raw_data = json.loads(cached_path.read_bytes())
    
    # WHO OData API puts the actual records inside a "value" key
    # Keep only the "both sexes" rows
    records = [r for r in raw_data.get("value", []) if r.get("Dim1") == "SEX_BTSX"]
    df = pd.DataFrame(records)
    
    # Clean up the table to make it tidy
    if not df.empty:
        # Keep only the relevant columns
        df = df[["SpatialDim", "TimeDim", "NumericValue"]]
        # Rename them to be readable and match our Eurostat styling
        df = df.rename(columns={
            "SpatialDim": "geo",
            "TimeDim": "year",
            "NumericValue": "life_expectancy"
        })
        
        # Drop rows where the value is missing
        df = df.dropna(subset=["life_expectancy"])
    
    return df

if __name__ == "__main__":
    print("Fetching WHO GHO Life Expectancy Data...")
    df_who = fetch_who_life_expectancy()
    print(df_who.head())