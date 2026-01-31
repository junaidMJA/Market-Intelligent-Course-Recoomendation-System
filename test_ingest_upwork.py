from market_engine.database import SessionLocal, engine
from market_engine import models
from market_engine.services.seeder import seed_historical_data
from sqlalchemy import text
import os

def run_test():
    db = SessionLocal()
    try:
        # Clear tables
        print("Clearing old data...")
        try:
            db.execute(text('TRUNCATE TABLE "JobPost" CASCADE'))
            db.execute(text('TRUNCATE TABLE "MarketTrend" CASCADE'))
        except Exception as e:
            db.rollback() 
            print(f"Truncate failed (might be SQLite? Using DELETE): {e}")
            db.execute(text('DELETE FROM "JobPost"'))
            db.execute(text('DELETE FROM "MarketTrend"'))
            
        db.commit()
        
        # Paths
        csv_path = "c:/Recoomendation System/market_engine/datasets/upwork-jobs.csv"
        skills_csv = "c:/Recoomendation System/skills.csv"
        
        # Run Seeder
        print("Starting ingestion...")
        seed_historical_data(db, csv_path, skills_csv)
        
        # Verify
        job_count = db.query(models.JobPost).count()
        trend_count = db.query(models.MarketTrend).count()
        print(f"Ingestion Complete.")
        print(f"JobPost Count: {job_count}")
        print(f"MarketTrend Count: {trend_count}")
        
        if job_count > 0:
            print("SUCCESS: Data ingested.")
        else:
            print("FAILURE: No jobs found.")
            
    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    run_test()
