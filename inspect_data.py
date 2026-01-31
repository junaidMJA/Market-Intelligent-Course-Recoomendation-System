from market_engine.database import SessionLocal
from market_engine import models
import json
from datetime import datetime

def datetime_serializer(o):
    if isinstance(o, datetime):
        return o.isoformat()
    return str(o)

def inspect():
    db = SessionLocal()
    try:
        print("--- JobPost Sample ---")
        job = db.query(models.JobPost).first()
        if job:
            job_dict = {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "skills": job.skills,
                "location": job.location,
                "source": job.source,
                "postedAt": job.postedAt,
                "salaryMin": job.salaryMin,
                "salaryMax": job.salaryMax
            }
            print(json.dumps(job_dict, default=datetime_serializer, indent=2))
        else:
            print("No JobPosts found.")

        print("\n--- MarketTrend Sample ---")
        trend = db.query(models.MarketTrend).order_by(models.MarketTrend.jobCount.desc()).first()
        if trend:
            trend_dict = {
                "skillName": trend.skillName,
                "demandScore": trend.demandScore,
                "jobCount": trend.jobCount,
                "history": trend.history
            }
            print(json.dumps(trend_dict, default=datetime_serializer, indent=2))
        else:
            print("No MarketTrends found.")
            
    finally:
        db.close()

if __name__ == "__main__":
    inspect()
