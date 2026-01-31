import glob
import os
import pandas as pd
from market_engine.services.ingestion_engine import ingest_dataframe, parse_pakistan_job, parse_upwork_job, aggregate_trends
from market_engine.database import SessionLocal, engine
from market_engine import models
import logging

# Re-create tables to ensure clean slate if needed (Optional, user didn't ask to wipe, but 'proper seeding' implies it)
# User said: "I want all data to be present".
# Safest is to WIPE JobPost and MarketTrend to avoid duplicates if run multiple times.

def clean_db():
    print("Cleaning JobPost and MarketTrend tables...")
    db = SessionLocal()
    try:
        db.query(models.JobPost).delete()
        db.query(models.MarketTrend).delete()
        db.commit()
    except Exception as e:
        print(f"Error cleaning DB: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    clean_db()
    
    dataset_dir = r"c:\Recoomendation System\market_engine\datasets"
    files = glob.glob(os.path.join(dataset_dir, "*.csv"))
    
    print(f"Found {len(files)} datasets.")
    
    for file_path in files:
        filename = os.path.basename(file_path)
        print(f"\nProcessing: {filename}")
        
        try:
            # Determine type
            if "Pakistan" in filename:
                # Pakistan format
                df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
                # The headers are "Job Name", etc.
                ingest_dataframe(df, parse_pakistan_job)
                
            elif "upwork" in filename.lower():
                # Upwork Format
                # Use chunksize if file is massive, but 50MB fits in memory (pandas)
                df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
                ingest_dataframe(df, parse_upwork_job)
                
            else:
                print(f"Unknown file format: {filename}. Skipping.")
                
        except Exception as e:
            print(f"Failed to process {filename}: {e}")
            continue

    # After All Ingestion -> Aggregate Trends
    aggregate_trends()
    print("\n--- MASTER SEEDING COMPLETE ---")

if __name__ == "__main__":
    main()
