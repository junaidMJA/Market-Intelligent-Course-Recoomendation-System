from market_engine.database import SessionLocal
from market_engine import models
import openai
import os
import json
import time

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

def vectorize_courses(batch_size=50):
    """
    Fetches all courses without vectors, generates embeddings in batches for efficiency.
    """
    db = SessionLocal()
    try:
        # Optimization: Fetch IDs of courses with vectors first to avoid duplicates
        existing_vector_ids = {cv.courseId for cv in db.query(models.CourseVector.courseId).all()}
        
        all_courses = db.query(models.Course).all()
        courses_to_process = [c for c in all_courses if c.id not in existing_vector_ids]
        
        total_remaining = len(courses_to_process)
        print(f"Total Courses: {len(all_courses)}. Remaining to vectorize: {total_remaining}.")
        
        if total_remaining == 0:
            print("All courses already vectorized.")
            return

        for i in range(0, total_remaining, batch_size):
            batch = courses_to_process[i:i + batch_size]
            contexts = []
            
            for course in batch:
                # Construct focused context (Title + Short Description + start of Desc)
                context = f"{course.title}. {course.short_description or ''}. "
                if course.description:
                    context += course.description[:1000]
                
                # Normalize text
                context = context.replace("\n", " ").strip()
                if not context:
                    context = "Empty Course"
                contexts.append(context)
            
            print(f"Processing batch {i//batch_size + 1}/{(total_remaining-1)//batch_size + 1} ({len(batch)} courses)...")
            
            try:
                # Batch API Call
                response = openai.embeddings.create(input=contexts, model="text-embedding-3-small")
                embeddings = [item.embedding for item in response.data]
                
                # Bulk Save
                for course, emb in zip(batch, embeddings):
                    cv = models.CourseVector(
                        courseId=course.id,
                        vector=emb
                    )
                    db.add(cv)
                
                db.commit()
                print(f"   Successfully saved {len(batch)} vectors.")
                
            except Exception as e:
                print(f"   Error in batch processing: {e}")
                db.rollback()
                time.sleep(2) # Backoff
                
        print("Course Vectorization Complete.")
        
    finally:
        db.close()

if __name__ == "__main__":
    vectorize_courses()
