import json
from datetime import datetime
from sqlalchemy.orm import Session
from market_engine import models
from openai import OpenAI
import requests
import os

# Initialize OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def fetch_live_jobs(db: Session, query: str):
    """
    Fetches live jobs from JSearch API via RapidAPI.
    """
    url = "https://jsearch.p.rapidapi.com/search"
    headers = {
        "X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY"),
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }
    querystring = {"query": query, "num_pages": "1"}

    print(f"Fetching live jobs for: {query}")
    try:
        response = requests.get(url, headers=headers, params=querystring)
        response.raise_for_status()
        data = response.json()
        
        jobs = data.get('data', [])
        for job_data in jobs:
            # logic to parse and save live jobs
            # Using LLM to extract clean skills from JD
            process_job_with_ai(db, job_data)
            
    except Exception as e:
        print(f"Error fetching jobs: {e}")

def process_job_with_ai(db: Session, job_data: dict):
    """
    Uses GPT-4o-mini to extract skills from a job description.
    """
    title = job_data.get('job_title')
    description = job_data.get('job_description')
    
    try:
        prompt = (
            "Extract a flat JSON list of technical skills and tools from the following job title and description. "
            "Only return the list of strings. Examples: ['Python', 'AWS', 'React'].\n\n"
            f"Title: {title}\nDescription: {description}"
        )
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" } # Ensure JSON if supported or just parse
        )
        
        raw_content = response.choices[0].message.content.strip()
        # Handle case where AI might return {"skills": [...]}
        data = json.loads(raw_content)
        if isinstance(data, dict):
            skills = data.get('skills', list(data.values())[0] if data.values() else [])
        else:
            skills = data
            
    except Exception as e:
        print(f"AI Extraction failed for {title}: {e}")
        skills = []

    # Save to db
    job = models.JobPost(
        title=title,
        company=job_data.get('employer_name'),
        description=description[:2000], # Trucate for safety
        skills=skills,
        location=f"{job_data.get('job_city', '')}, {job_data.get('job_country', '')}",
        source="RapidAPI-Live",
        postedAt=datetime.utcnow() 
    )
    db.add(job)
    db.commit()
    print(f"Saved Live Job: {title}")
