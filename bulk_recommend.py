from market_engine.database import SessionLocal
from market_engine import models
from market_engine.services.recommendation import generate_recommendations
import json

def run_all_recommendations():
    db = SessionLocal()
    try:
        # Fetch all students
        students = db.query(models.Student).all()
        print(f"Starting bulk recommendations for {len(students)} students...\n")
        
        for student in students:
            # Get goal to display info
            goal = db.query(models.StudentGoal).filter_by(studentId=student.id).first()
            role = goal.targetRole if goal else "No Goal Set"
            
            print(f"--- Student: {student.clerk_user_id} | Goal: {role} ---")
            
            # Generate recommendations
            recommendations = generate_recommendations(db, student.id)
            
            if not recommendations:
                print("   No recommendations generated (Check CourseVector data).\n")
                continue
                
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec['title'].upper()} (Relevance Score: {rec['score']}%)")
                
                # Handling the new JSON reasoning format
                reasoning = rec['reasoning']
                if isinstance(reasoning, dict):
                    print(f"      - Summary: {reasoning.get('summary')}")
                    print(f"      - Analytics & Insights:")
                    for bullet in reasoning.get('analytics', []):
                        print(f"          * {bullet}")
                    print(f"      - Social Proof: {reasoning.get('peer_tagline')}")
                else:
                    print(f"      - Reasoning: {reasoning}")
                print("")
            print("-" * 70 + "\n")
            
        print("Bulk Recommendation Generation Complete.")
        
    except Exception as e:
        print(f"Bulk Recommendation Failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_all_recommendations()
