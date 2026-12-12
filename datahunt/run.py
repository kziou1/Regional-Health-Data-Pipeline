import argparse
from pathlib import Path
from datahunt.clean import clean_and_merge_structured, process_unstructured
from datahunt.model import train_and_evaluate

def main():
    # R9 Requirement: Accept a command-line argument for the track
    parser = argparse.ArgumentParser(description="Run the DataHunt ML pipeline.")
    parser.add_argument("--track", type=str, required=True, help="The project track (e.g., healthai)")
    args = parser.parse_args()

    if args.track.lower() != "healthai":
        print(f"Track '{args.track}' is not supported in this repository. Please use '--track healthai'.")
        return

    print(f"=== Starting DataHunt Pipeline for Track: {args.track.upper()} ===\n")
    
    processed_dir = Path("data/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Ingestion and Cleaning (R2, R3, R4, R5)
    print("--- STEP 1: Data Ingestion & Cleaning ---")
    df_structured = clean_and_merge_structured()
    structured_path = processed_dir / "structured_dataset.parquet"
    df_structured.to_parquet(structured_path, index=False)
    print(f"Saved structured data to {structured_path}\n")
    
    # 2. Unstructured Feature Extraction (R6)
    print("--- STEP 2: Unstructured Feature Extraction ---")
    df_unstructured = process_unstructured()
    if not df_unstructured.empty:
        unstructured_path = processed_dir / "unstructured_features.parquet"
        df_unstructured.to_parquet(unstructured_path, index=False)
        print(f"Saved unstructured features to {unstructured_path}\n")
        
    # 3. Baseline Model Training & Evaluation (R7)
    print("--- STEP 3: Model Training & Evaluation ---")
    train_and_evaluate()
    
    print("\n=== Pipeline Completed Successfully! ===")

if __name__ == "__main__":
    main()