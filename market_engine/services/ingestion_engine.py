import pandas as pd
import random
from datetime import datetime, timedelta
from market_engine import models
from market_engine.database import SessionLocal
from market_engine.utils.keywords import ALL_HARD_SKILLS, SOFT_SKILLS
import re
import json
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Compile Regex Patterns Once for High Performance
HARD_REGEX = re.compile(r'\b(' + '|'.join(map(re.escape, ALL_HARD_SKILLS)) + r')\b', re.IGNORECASE)
SOFT_REGEX = re.compile(r'\b(' + '|'.join(map(re.escape, SOFT_SKILLS)) + r')\b', re.IGNORECASE)

# Mapping for normalization: {lowercase: canonical}
CANONICAL_MAP = {s.lower(): s for s in ALL_HARD_SKILLS.union(SOFT_SKILLS)}

def shift_date_logic(original_date=None):
    """
    Shifts a date to be within Jan 2024 - Dec 2025.
    Weighted: 30% chance 2024, 70% chance 2025.
    """
    start_2024 = datetime(2024, 1, 1)
    end_2024 = datetime(2024, 12, 31)
    start_2025 = datetime(2025, 1, 1)
    end_2025 = datetime(2025, 12, 31)

    is_2025 = random.random() < 0.7  # 70% bias to 2025

    if is_2025:
        start = start_2025
        end = end_2025
    else:
        start = start_2024
        end = end_2024

    delta = end - start
    random_days = random.randrange(delta.days)
    new_date = start + timedelta(days=random_days)
    
    return new_date

def extract_skills_text(text):
    if not isinstance(text, str):
        return []
    
    found_tokens = set()
    found_tokens.update(HARD_REGEX.findall(text))
    found_tokens.update(SOFT_REGEX.findall(text))
            
    # Normalize to canonical taxonomy names
    return list({CANONICAL_MAP.get(token.lower(), token) for token in found_tokens})

def parse_pakistan_job(row):
    """
    Parses a row from 'Pakistan Available Job Dec 19 - Mar-21.csv'
    Headers: Job Name, label, Company Name, Job Type, Experience Required, Department, JD, City, Date Posted
    """
    try:
        title = row.get("Job Name", "Unknown")
        company = row.get("Company Name", "Unknown")
        desc = row.get("JD", "")
        # Fallback if JD is na
        if pd.isna(desc): desc = ""
        
        # Skill Extraction
        skills = extract_skills_text(desc + " " + title)
        
        # Date Logic
        posted_at = shift_date_logic()
        
        return {
            "title": title,
            "company": company,
            "description": desc,
            "skills": skills,
            "salaryMin": 0.0, # Not available in this dataset
            "salaryMax": 0.0,
            "location": row.get("City", "Pakistan"),
            "source": "Pakistan-History-Simulated",
            "postedAt": posted_at
        }
    except Exception as e:
        logger.error(f"Error parsing Pakistan row: {e}")
        return None

def parse_upwork_job(row):
    """
    Parses a row from Upwork CSV variants.
    Headers: title, link, published_date, is_hourly, hourly_low, hourly_high, budget, country
    """
    try:
        title = row.get("title", "Unknown")
        link = row.get("link", "")
        desc = row.get("description", "") # distinct from link
        
        # Some Upwork CSVs might not have description, check
        if pd.isna(desc): desc = ""
        
        # Skill Extraction (Upwork often has a 'skills' column, checking if it exists in kwargs might be complex, 
        # but let's assume we extract from text to be consistent unless column exists)
        skills = extract_skills_text(desc + " " + title)
        
        # Date Logic (Override actual 2024 date to ensure distribution into 2025 as requested)
        posted_at = shift_date_logic()
        
        # Salary logic
        hourly_low = row.get("hourly_low", 0)
        hourly_high = row.get("hourly_high", 0)
        budget = row.get("budget", 0)
        
        # Clean salary
        def clean_money(val):
            try:
                if pd.isna(val) or val == "": return 0.0
                return float(str(val).replace("$", "").replace(",", ""))
            except:
                return 0.0

        s_min = clean_money(hourly_low)
        s_max = clean_money(hourly_high)
        if s_min == 0 and clean_money(budget) > 0:
            s_min = clean_money(budget)
            s_max = clean_money(budget)
            
        return {
            "title": title,
            "company": "Upwork",
            "description": desc + f" Link: {link}",
            "skills": skills,
            "salaryMin": s_min,
            "salaryMax": s_max,
            "location": row.get("country", "Remote"),
            "source": "Upwork-Simulated",
            "postedAt": posted_at
        }
    except Exception as e:
        logger.error(f"Error parsing Upwork row: {e}")
        return None

def ingest_dataframe(df, parser_func, batch_size=1000):
    db = SessionLocal()
    buffer = []
    
    print(f"Ingesting {len(df)} rows...")
    
    for _, row in df.iterrows():
        job_data = parser_func(row)
        if not job_data: continue
        
        # Create JobPost Object
        job = models.JobPost(
            title=job_data["title"],
            company=job_data["company"],
            description=job_data["description"][:5000], # Truncate to fit
            skills=job_data["skills"],
            salaryMin=job_data["salaryMin"],
            salaryMax=job_data["salaryMax"],
            location=job_data["location"],
            source=job_data["source"],
            postedAt=job_data["postedAt"]
        )
        buffer.append(job)
        
        # Update MarketTrend (In-Memory Aggregation could be faster, but let's do simple upsert approach or separate step? 
        # Ideally, we dump Jobs first, then Aggregate. But user wants MarketTrend populated.)
        
        # Optimization: We won't update MarketTrend row-by-row to avoid DB thrashing.
        # We will bulk insert jobs, then run an AGGREGATION query.
        
        if len(buffer) >= batch_size:
            db.bulk_save_objects(buffer)
            db.commit()
            print(f"Persisted {batch_size} jobs...")
            buffer = []
            
    if buffer:
        db.bulk_save_objects(buffer)
        db.commit()
    
    db.close()

def aggregate_trends():
    """
    Re-calculates MarketTrend table based on ALL JobPosts.
    """
    print("Aggregating Trends (Re-building MarketTrend)...")
    db = SessionLocal()
    
    # clear existing trends
    db.query(models.MarketTrend).delete()
    db.commit()
    
    # Fetch all jobs (generators might be better for 100k, but let's try raw SQL for speed)
    # Actually, iterate processing
    
    # Logic:
    # 1. Map Skill -> {Count, TotalSalary, History: {2024: x, 2025: y}}
    
    skill_stats = {} 
    
    # We will fetch only 'skills' and 'postedAt' columns to save memory
    jobs = db.query(models.JobPost.skills, models.JobPost.postedAt, models.JobPost.salaryMin).all()
    
    print(f"Processing {len(jobs)} jobs for trends...")
    
    for j_skills, j_date, j_salary in jobs:
        if not j_skills: continue
        
        # j_skills is already a list (JSON)
        year = str(j_date.year)
        
        for skill in j_skills:
            if skill not in skill_stats:
                skill_stats[skill] = {
                    "count": 0,
                    "salary_sum": 0,
                    "salary_count": 0,
                    "history": {"2024": 0, "2025": 0}
                }
            
            stats = skill_stats[skill]
            stats["count"] += 1
            if j_salary:
                stats["salary_sum"] += j_salary
                stats["salary_count"] += 1
            
            if year in stats["history"]:
                stats["history"][year] += 1
                
    # Persist Trends
    trend_buffer = []
    for skill, data in skill_stats.items():
        avg_sal = 0
        if data["salary_count"] > 0:
            avg_sal = data["salary_sum"] / data["salary_count"]
            
        # Demand Score = Simple Count for now (normalized later if needed)
        # Or bias towards 2025 growth?
        
        t = models.MarketTrend(
            skillName=skill,
            demandScore=float(data["count"]), # Simple popularity
            jobCount=data["count"],
            avgSalary=avg_sal,
            history=data["history"]
        )
        trend_buffer.append(t)
        
    db.bulk_save_objects(trend_buffer)
    db.commit()
    db.close()
    print("Trend Aggregation Complete.")
