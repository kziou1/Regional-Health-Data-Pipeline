import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

# Import your ingestion functions
from datahunt.eurostat_io import fetch_hospital_beds_sdmx, fetch_causes_of_death_jsonstat
from datahunt.other_api import fetch_who_life_expectancy
from datahunt.unstructured import fetch_pubmed_abstracts

def calculate_join_loss(df_before: pd.DataFrame, df_after: pd.DataFrame, step_name: str):
    """Calculate and print the fraction of rows lost during a merge to satisfy R5."""
    lost_rows = len(df_before) - len(df_after)
    loss_pct = (lost_rows / len(df_before)) * 100 if len(df_before) > 0 else 0
    print(f"[{step_name}] Rows before: {len(df_before)} | Rows after: {len(df_after)} | Loss: {loss_pct:.1f}%")

def clean_and_merge_structured():
    """Merges Eurostat and WHO data into a single processed Parquet table."""
    print("Fetching and cleaning structured data...")
    
    # 1. Fetch data
    df_beds = fetch_hospital_beds_sdmx(start_year=2015)
    df_deaths = fetch_causes_of_death_jsonstat(start_year=2015)
    df_who = fetch_who_life_expectancy()
    
    # 2. Clean and prep Eurostat data
    df_beds = df_beds.rename(columns={"value": "beds_per_100k"})
    df_deaths = df_deaths.rename(columns={"value": "mortality_rate"})
    # Ensure time is integer for merging
    df_beds["time"] = df_beds["time"].astype(int)
    df_deaths["time"] = df_deaths["time"].astype(int)
    
    # Merge Eurostat datasets on region (geo) and year (time)
    df_eurostat = pd.merge(df_beds, df_deaths, on=["geo", "time"], how="inner")
    calculate_join_loss(df_deaths, df_eurostat, "Eurostat Merge (Beds + Deaths)")
    
    # Keep only NUTS-2 regions (4-character codes), not national or NUTS-1 rows
    df_eurostat = df_eurostat[df_eurostat["geo"].str.len() == 4].copy()

    # 3. Clean and prep WHO data
    # WHO uses ISO-3 (e.g., GRC). Eurostat uses custom 2-letter codes (e.g., EL).
    # We extract the 2-letter country prefix from Eurostat's NUTS-2 regional codes
    df_eurostat["country_prefix"] = df_eurostat["geo"].str[:2]
    
    # Map WHO ISO-3 to Eurostat 2-letter codes
    who_to_euro = {"AUT": "AT", "GRC": "EL", "DEU": "DE", "FRA": "FR", "ITA": "IT", "ESP": "ES"}
    df_who["country_prefix"] = df_who["geo"].map(who_to_euro)
    df_who = df_who.dropna(subset=["country_prefix"])
    df_who["year"] = df_who["year"].astype(int)

    #command to drop duplicates.
    df_who = df_who.drop_duplicates(subset=["country_prefix", "year"])
    
    # 4. Final Merge: Join regional Eurostat data with national WHO data
    df_final = pd.merge(
        df_eurostat, 
        df_who[["country_prefix", "year", "life_expectancy"]], 
        left_on=["country_prefix", "time"], 
        right_on=["country_prefix", "year"], 
        how="inner"
    )
    
    # Clean up redundant columns and drop any remaining NaNs
    df_final = df_final.drop(columns=["country_prefix", "year"]).dropna()
    calculate_join_loss(df_eurostat, df_final, "Final Merge (Eurostat + WHO)")
    
    return df_final

def process_unstructured():
    """Extracts TF-IDF features from PubMed abstracts to satisfy R6."""
    print("\nFetching and processing unstructured text...")
    df_text = fetch_pubmed_abstracts(max_results=500)
    
    if df_text.empty:
        return df_text
        
    # Apply TF-IDF to convert text into ML-ready numerical features (R6)
    vectorizer = TfidfVectorizer(max_features=10, stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(df_text["abstract"])
    
    # Create a DataFrame of the features
    feature_names = vectorizer.get_feature_names_out()
    df_tfidf = pd.DataFrame(tfidf_matrix.toarray(), columns=[f"tfidf_{w}" for w in feature_names])
    df_tfidf["pmid"] = df_text["pmid"]
    
    return df_tfidf

if __name__ == "__main__":
    # Create the processed data directory
    processed_dir = Path("data/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # Process Structured Data
    df_structured = clean_and_merge_structured()
    structured_path = processed_dir / "structured_dataset.parquet"
    df_structured.to_parquet(structured_path, index=False)
    print(f"\nSaved structured data to {structured_path}")
    print(df_structured.head())
    
    # Process Unstructured Data
    df_unstructured = process_unstructured()
    if not df_unstructured.empty:
        unstructured_path = processed_dir / "unstructured_features.parquet"
        df_unstructured.to_parquet(unstructured_path, index=False)
        print(f"\nSaved unstructured TF-IDF features to {unstructured_path}")
        print(df_unstructured.head())