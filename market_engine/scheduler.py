from apscheduler.schedulers.background import BackgroundScheduler
from market_engine.services.ingestor import fetch_live_jobs
from market_engine.services.course_processor import vectorize_courses
from market_engine.services.ingestion_engine import aggregate_trends
from market_engine.database import SessionLocal
import os

def scheduled_market_update():
    """
    Step 2 & 4: Periodic Market Ingestion and Trend Aggregation
    """
    print("Starting scheduled market update...")
    db = SessionLocal()
    try:
        # Step 2: Fetch live jobs for common roles
        roles = ["Software Engineer", "Full Stack Developer", "Data Scientist", "DevOps Engineer"]
        for role in roles:
            fetch_live_jobs(db, role)
        
        # Step 4: Re-aggregate trends based on new data
        aggregate_trends()
        print("Scheduled market update complete.")
    except Exception as e:
        print(f"Error in scheduled market update: {e}")
    finally:
        db.close()

def scheduled_course_processing():
    """
    Step 5: Periodic Course Vectorization
    """
    print("Starting scheduled course vectorization...")
    try:
        vectorize_courses()
    except Exception as e:
        print(f"Error in scheduled course processing: {e}")

def start_scheduler():
    scheduler = BackgroundScheduler()
    
    # Run market update every 15 days (configurable)
    interval = int(os.getenv("FETCH_INTERVAL_DAYS", 15))
    scheduler.add_job(scheduled_market_update, 'interval', days=interval)
    
    # Run course vectorization nightly (e.g., at 2 AM)
    scheduler.add_job(scheduled_course_processing, 'cron', hour=2)
    
    scheduler.start()
    print("Scheduler started.")
