from market_engine.database import SessionLocal
from market_engine import models
import traceback

def check_data():
    db = SessionLocal()
    try:
        try:
            student_count = db.query(models.Student).count()
            print(f"Students: {student_count}")
        except Exception as e:
            print(f"Error counting Students: {e}")
            
        try:
            job_count = db.query(models.JobPost).count()
            print(f"Job Posts: {job_count}")
        except Exception as e:
            print(f"Error counting JobPost: {e}")

        try:
            trend_count = db.query(models.MarketTrend).count()
            print(f"Market Trends: {trend_count}")
        except Exception as e:
            print(f"Error counting MarketTrend: {e}")
            
    finally:
        db.close()

if __name__ == "__main__":
    check_data()
