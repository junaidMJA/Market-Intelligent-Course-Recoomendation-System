import pandas as pd
import json
import os
import re
from datetime import datetime
from sqlalchemy.orm import Session
from market_engine import models
from market_engine.utils.data_curation import curate_skills

def seed_historical_data(db: Session, csv_path: str, skills_csv: str):
    """
    Seeds history from the Upwork Jobs CSV (2024).
    """
    # 1. Curate Skills
    seeds_path = os.path.join(os.path.dirname(__file__), "..", "seeds.json")
    if not os.path.exists(seeds_path):
        seeds = curate_skills(skills_csv, seeds_path)
    else:
        with open(seeds_path, 'r') as f:
            seeds = json.load(f)

    # 2. Load Jobs CSV
    if not os.path.exists(csv_path):
        print(f"Dataset not found: {csv_path}")
        return

    print(f"Loading jobs from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Upwork CSV Columns: title,link,description,published_date,is_hourly,hourly_low,hourly_high,budget,country
    
    skill_counts = {} # skill -> {year: count}
    
    print(f"Processing {len(df)} jobs...")
    
    for _, row in df.iterrows():
        try:
            # Parse Date
            # Format: "2024-02-17 09:09:54+00:00"
            date_str = str(row['published_date'])
            try:
                # Handle ISO format
                if '+' in date_str:
                    dt = datetime.fromisoformat(date_str)
                else:
                    dt = pd.to_datetime(date_str)
            except:
                dt = datetime.now() # Fallback
            
            year = str(dt.year)
            
            # Extract Text
            description = str(row['description'])
            title = str(row['title'])
            
            # Extract Skills
            # Strategy 1: Look for "Skills:" in description
            found_skills = []
            
            # Regex to find "Skills:" followed by text
            skills_match = re.search(r'Skills:\s*(.*?)(?:\n|Country:|Category:|$)', description, re.IGNORECASE)
            if skills_match:
                raw_skills = skills_match.group(1)
                # Split by comma or known separators
                extracted = [s.strip() for s in re.split(r',|;', raw_skills) if s.strip()]
                # Normalize against our seeds if needed, or just keep them
                # For now, let's just keep them if they match our seed list (to be safe) or assume they are valid
                # But to maintain consistency with MarketTrend, we might want to map them to seed skills
                # Let's add them all, but only count trends for known seeds OR new discovered ones?
                # The prompt said "Feedback Loop... add it to Tracked Skills". 
                # For this seeder, let's simpler: matches against seeds + explicitly listed ones
                
                # Check against seeds to normalize casing
                for s in extracted:
                    s_lower = s.lower()
                    # Try to match with known seeds
                    matched = False
                    for seed in seeds:
                        if seed.lower() == s_lower:
                            found_skills.append(seed)
                            matched = True
                            break
                    if not matched:
                        # Add as new skill potentially?
                        found_skills.append(s)
            
            # Strategy 2: Keyword match in full text if no explicit skills found OR to augment
            if not found_skills:
                combined_text = (title + " " + description).lower()
                for skill in seeds:
                     if skill in combined_text: # logic: \b match preferred but simple for now
                         found_skills.append(skill)
            
            # Deduplicate
            found_skills = list(set(found_skills))

            # Track trends
            for skill in found_skills:
                if skill not in skill_counts:
                    skill_counts[skill] = {}
                skill_counts[skill][year] = skill_counts[skill].get(year, 0) + 1

            # Create JobPost record
            # Truncate description if too long (Postgres text is unlimited but good practice)
            job = models.JobPost(
                title=row['title'],
                company="Upwork", # No company name in dataset
                description=description[:5000], # limit
                skills=found_skills,
                location=str(row['country']),
                source="Upwork-2024",
                postedAt=dt
            )
            db.add(job)
            
        except Exception as e:
            # print(f"Error processing row: {e}")
            continue
            
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error committing jobs: {e}")
        
    print("JobPost table seeded.")

    # 3. Create MarketTrends
    print("Updating MarketTrend table...")
    for skill, years in skill_counts.items():
        total_count = sum(years.values())
        
        # Calculate a mock demand score
        demand_score = min(100, (total_count / 10) * 100) # Adjusted scale for smaller sample or generally
        
        trend = db.query(models.MarketTrend).filter_by(skillName=skill).first()
        if not trend:
            trend = models.MarketTrend(
                skillName=skill,
                demandScore=demand_score,
                jobCount=total_count,
                history=years
            )
            db.add(trend)
        else:
            trend.jobCount += total_count
            existing_history = trend.history or {}
            for yr, count in years.items():
                existing_history[yr] = existing_history.get(yr, 0) + count
            trend.history = existing_history
            
    db.commit()
    print("MarketTrend table seeded.")
