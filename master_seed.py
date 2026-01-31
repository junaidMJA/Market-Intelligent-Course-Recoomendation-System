"""
MASTER SEEDING SCRIPT FOR PRODUCTION DEPLOYMENT
================================================
This script handles the complete initialization of your Market Intelligence Engine.

Run this ONCE after deploying to a fresh remote database to populate:
1. Job Market Data (886k+ records)
2. Market Trends (83 skills with demand scores)
3. Course Vectors (for semantic search)

Usage:
    python master_seed.py

Environment Variables Required:
    - DATABASE_URL: PostgreSQL connection string
    - OPENAI_API_KEY: For course vectorization
"""

import glob
import os
import pandas as pd
from market_engine.services.ingestion_engine import ingest_dataframe, parse_pakistan_job, parse_upwork_job, aggregate_trends
from market_engine.services.course_processor import vectorize_courses
from market_engine.database import SessionLocal
from market_engine import models
import time

def clean_market_data():
    """
    Cleans JobPost and MarketTrend tables to avoid duplicates.
    CAUTION: This preserves Student, Course, and Enrollment data.
    """
    print("🧹 Cleaning JobPost and MarketTrend tables...")
    db = SessionLocal()
    try:
        db.query(models.JobPost).delete()
        db.query(models.MarketTrend).delete()
        db.commit()
        print("✅ Market data tables cleaned.")
    except Exception as e:
        print(f"❌ Error cleaning DB: {e}")
        db.rollback()
    finally:
        db.close()

def seed_job_data():
    """
    Ingests all CSV datasets from the datasets folder.
    Handles both Pakistan and Upwork formats.
    """
    dataset_dir = r"c:\Recoomendation System\market_engine\datasets"
    files = glob.glob(os.path.join(dataset_dir, "*.csv"))
    
    print(f"\n📊 Found {len(files)} dataset files.")
    
    for file_path in files:
        filename = os.path.basename(file_path)
        print(f"\n📥 Processing: {filename}")
        
        try:
            if "Pakistan" in filename:
                df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
                ingest_dataframe(df, parse_pakistan_job)
            elif "upwork" in filename.lower():
                df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
                ingest_dataframe(df, parse_upwork_job)
            else:
                print(f"⚠️ Unknown format: {filename}. Skipping.")
        except Exception as e:
            print(f"❌ Failed to process {filename}: {e}")
            continue

def seed_market_trends():
    """
    Aggregates job data into MarketTrend table with demand scores.
    """
    print("\n📈 Aggregating Market Trends...")
    aggregate_trends()
    print("✅ Market trends generated.")

def seed_course_vectors():
    """
    Generates OpenAI embeddings for all courses in the database.
    This enables semantic search in the recommendation engine.
    """
    print("\n🧠 Vectorizing Courses (this may take a few minutes)...")
    vectorize_courses()
    print("✅ Course vectors generated.")

def verify_seeding():
    """
    Prints statistics to verify successful seeding.
    """
    db = SessionLocal()
    try:
        job_count = db.query(models.JobPost).count()
        trend_count = db.query(models.MarketTrend).count()
        vector_count = db.query(models.CourseVector).count()
        course_count = db.query(models.Course).count()
        
        print("\n" + "="*60)
        print("📊 SEEDING VERIFICATION REPORT")
        print("="*60)
        print(f"✅ Job Posts: {job_count:,}")
        print(f"✅ Market Trends: {trend_count}")
        print(f"✅ Courses: {course_count}")
        print(f"✅ Course Vectors: {vector_count}/{course_count}")
        print("="*60)
        
        if vector_count < course_count:
            print("⚠️ WARNING: Not all courses are vectorized. Run vectorize_courses() again.")
        
    finally:
        db.close()

def main():
    """
    Master orchestration function.
    """
    print("="*60)
    print("🚀 MASTER SEEDING SCRIPT - Market Intelligence Engine")
    print("="*60)
    
    start_time = time.time()
    
    # Step 1: Clean old market data (preserves courses and students)
    clean_market_data()
    
    # Step 2: Ingest job market data
    seed_job_data()
    
    # Step 3: Generate market trends
    seed_market_trends()
    
    # Step 4: Vectorize courses for semantic search
    seed_course_vectors()
    
    # Step 5: Verify everything
    verify_seeding()
    
    elapsed = time.time() - start_time
    print(f"\n⏱️ Total seeding time: {elapsed/60:.2f} minutes")
    print("✅ MASTER SEEDING COMPLETE - System Ready for Production")

if __name__ == "__main__":
    main()
