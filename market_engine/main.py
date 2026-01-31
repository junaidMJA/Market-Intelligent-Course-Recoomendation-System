from fastapi import FastAPI, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from market_engine.database import engine, get_db, Base
from market_engine import models
import uvicorn

from market_engine.services.seeder import seed_historical_data
import os

from market_engine.scheduler import start_scheduler

app = FastAPI(title="Market Intelligence Recommendation Engine")

# Start background scheduler
@app.on_event("startup")
def startup_event():
    start_scheduler()

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Market Intelligence Engine is running"}

# Trigger jobs manually for testing
@app.post("/jobs/ingest-history")
def trigger_history_ingestion(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    csv_path = "c:/Recoomendation System/market_engine/datasets/upwork-jobs.csv"
    skills_csv = "c:/Recoomendation System/skills.csv"
    
    background_tasks.add_task(seed_historical_data, db, csv_path, skills_csv)
    return {"message": "Historical data ingestion triggered in background"}

from .services.ingestor import fetch_live_jobs

@app.post("/jobs/ingest-live")
def trigger_live_ingestion(background_tasks: BackgroundTasks, query: str = "Software Engineer", db: Session = Depends(get_db)):
    background_tasks.add_task(fetch_live_jobs, db, query)
    return {"message": f"Live data ingestion for '{query}' triggered"}

from .services.recommendation import generate_recommendations

@app.post("/recommendations/generate/{student_id}")
def trigger_recommendations(student_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(generate_recommendations, db, student_id)
    return {"message": f"Recommendation generation for student {student_id} triggered"}

from pydantic import BaseModel

class StudentGoalSchema(BaseModel):
    target_role: str
    target_income: float = 0.0

@app.post("/student/{student_id}/goal")
def set_student_goal(student_id: str, goal: StudentGoalSchema, db: Session = Depends(get_db)):
    # Upsert logic
    existing_goal = db.query(models.StudentGoal).filter_by(studentId=student_id).first()
    if existing_goal:
        existing_goal.targetRole = goal.target_role
        existing_goal.targetIncome = goal.target_income
    else:
        new_goal = models.StudentGoal(
            studentId=student_id,
            targetRole=goal.target_role,
            targetIncome=goal.target_income
        )
        db.add(new_goal)
        
    db.commit()
    return {"message": "Goal updated", "student_id": student_id, "role": goal.target_role}

@app.post("/courses/process-vectors")
def process_course_vectors(background_tasks: BackgroundTasks):
    from market_engine.services.course_processor import vectorize_courses
    background_tasks.add_task(vectorize_courses)
    return {"message": "Course vectorization started in background."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
