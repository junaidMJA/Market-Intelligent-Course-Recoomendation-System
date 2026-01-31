from market_engine.database import SessionLocal
from market_engine import models
from sqlalchemy import text
import json
from datetime import datetime

def update_monthly_trends():
    db = SessionLocal()
    try:
        print("📊 Aggregating monthly demand for all skills (processing 886k records)...")
        
        # High-performance SQL to unnest JSON skills and group by month
        sql = text("""
            SELECT 
                skill, 
                TO_CHAR(date_trunc('month', "postedAt"), 'YYYY-MM') as month_key,
                COUNT(*) as occurrences
            FROM (
                SELECT 
                    json_array_elements_text(skills) as skill,
                    "postedAt"
                FROM "JobPost"
                WHERE skills IS NOT NULL
            ) as skill_extraction
            GROUP BY skill, month_key
            HAVING COUNT(*) > 5
            ORDER BY skill, month_key
        """)
        
        results = db.execute(sql).fetchall()
        print(f"✅ Found {len(results)} skill-month data points.")
        
        # Organize data by skill
        skill_history = {}
        for skill, month_key, count in results:
            if skill not in skill_history:
                skill_history[skill] = {}
            skill_history[skill][month_key] = count
            
        # Update MarketTrend table
        trends = db.query(models.MarketTrend).all()
        print(f"🔄 Updating {len(trends)} trend records...")
        
        updated_count = 0
        for trend in trends:
            # Match by skill name (case insensitive)
            history = skill_history.get(trend.skillName)
            if not history:
                # Try finding case-insensitive match
                for s_name, s_data in skill_history.items():
                    if s_name.lower() == trend.skillName.lower():
                        history = s_data
                        break
            
            if history:
                # Sort the keys chronologically
                sorted_history = dict(sorted(history.items()))
                trend.history = sorted_history
                updated_count += 1
                
            if updated_count % 100 == 0:
                db.commit() # Periodic commit
                
        db.commit()
        print(f"✨ Monthly trends updated for {updated_count} skills.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_monthly_trends()
