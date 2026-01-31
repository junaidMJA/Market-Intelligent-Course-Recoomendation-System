import time
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from market_engine.database import SessionLocal
from market_engine import models
from market_engine.services.ingestor import fetch_live_jobs
from market_engine.services.recommendation import generate_recommendations
from update_monthly_trends import update_monthly_trends

# Setup detailed logging for evaluation demo
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("MarketIntelligenceScheduler")

def orchestrate_engine():
    """
    The master workflow that connects all modules of the FYP system.
    """
    logger.info("🚀 ORCHESTRATION START: Initiating Full Market Intelligence Cycle")
    db = SessionLocal()
    
    try:
        # STEP 1: Fetch New Real-Time Data
        # In a real demo, we fetch for highest growth roles
        target_roles = ["Full Stack Developer", "Data Scientist", "Cybersecurity Analyst", "Health Coach"]
        logger.info(f"Step 1/4: Fetching live jobs for {len(target_roles)} core roles...")
        for role in target_roles:
            # This triggers the JSearch API and AI Skill Extraction logic
            fetch_live_jobs(db, role)
        
        # STEP 2: Multi-Resolution Trend Analysis
        # Processes all 886k+ historical records + new live jobs to update charts
        logger.info("Step 2/4: Regenerating Monthly Market Trends & Trajectories...")
        update_monthly_trends()
        
        # STEP 3: Refresh Personalized Recommendations
        # Personalizes recommendations for all students based on updated trends
        students = db.query(models.Student).all()
        logger.info(f"Step 3/4: Updating personalized recommendations for {len(students)} students...")
        for student in students:
            # Logic: Skill Gap Analysis -> Semantic Search -> GPT Reasoning -> Chart Generation
            generate_recommendations(db, student.id)
            
        # STEP 4: Unmet Demand Audit
        # (Implicitly handled inside generate_recommendations, saving to CourseDemand table)
        demand_count = db.query(models.CourseDemand).count()
        logger.info(f"Step 4/4: Audit complete. Total unmet skills identified for instructors: {demand_count}")
        
        logger.info("✅ ORCHESTRATION COMPLETE: System is sync'd with current market reality.")

    except Exception as e:
        logger.error(f"❌ Critical Error in Orchestration: {e}")
    finally:
        db.close()

def start_scheduler():
    scheduler = BlockingScheduler()
    
    # Schedule the master cycle to run Weekly (Standard for Market Intelligence)
    # For demo purposes, you can show it scheduled every Sunday at midnight
    scheduler.add_job(orchestrate_engine, 'cron', day_of_week='sun', hour=0, minute=0)
    
    # Also add a one-time immediate run for testing/demo if needed
    # scheduler.add_job(orchestrate_engine, 'date') 

    logger.info("⏰ Scheduler Active: Monitoring for Market Shifts and Skill Demand...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")

if __name__ == "__main__":
    # In your evaluation, you can run this script to show the background logic
    # or just show the code to explain the 'Market Feedback Loop'.
    start_scheduler()
