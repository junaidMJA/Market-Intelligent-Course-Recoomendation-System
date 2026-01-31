from market_engine.database import SessionLocal
from market_engine import models
from market_engine.services.recommendation import generate_recommendations
import uuid

def simulate_full_workflow():
    db = SessionLocal()
    try:
        # 1. Create a Test Student
        student_id = str(uuid.uuid4())
        clerk_id = f"clerk_{student_id[:8]}"
        
        print(f"--- Step 8: Creating Student Profile ---")
        student = models.Student(id=student_id, clerk_user_id=clerk_id)
        db.add(student)
        db.flush()
        
        # 2. Set Career Goal (Step 8)
        print(f"--- Step 8: Setting Career Goal (Full Stack Developer) ---")
        goal = models.StudentGoal(
            studentId=student_id,
            targetRole="Full Stack Developer",
            targetIncome=120000.0
        )
        db.add(goal)
        db.commit()
        
        # 3. Simulate Recommendations (Steps 6-8)
        # This will use MarketTrend (Step 4) and Courses (Step 5)
        print(f"\n--- Generating Intelligent Recommendations ---")
        # NOTE: This may use keyword fallback if CourseVector table is not migrated yet
        recommendations = generate_recommendations(db, student_id)
        
        print(f"\nResults for {clerk_id}:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec['title']} (Score: {rec['score']})")
            print(f"   Reasoning: {rec['reasoning']}\n")
            
    except Exception as e:
        print(f"Workflow Test Failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    simulate_full_workflow()
