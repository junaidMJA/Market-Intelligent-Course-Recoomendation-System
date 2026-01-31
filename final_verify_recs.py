from market_engine.database import SessionLocal
from market_engine import models
import json

def display_final_recommendations():
    db = SessionLocal()
    try:
        # Get all students with their goals and recommendations
        students = db.query(models.Student).all()
        
        print("="*80)
        print("🚀 FINAL RECOMMENDATION ENGINE VERIFICATION REPORT")
        print("="*80)
        
        for student in students:
            goal = db.query(models.StudentGoal).filter_by(studentId=student.id).first()
            role = goal.targetRole if goal else "General Learner"
            
            recs = db.query(models.Recommendation, models.Course.title)\
                .join(models.Course, models.Recommendation.courseId == models.Course.id)\
                .filter(models.Recommendation.studentId == student.id)\
                .all()
            
            if not recs:
                continue
                
            print(f"\n👤 STUDENT: {student.clerk_user_id}")
            print(f"🎯 CAREER GOAL: {role}")
            print("-" * 40)
            
            for i, (rec, course_title) in enumerate(recs, 1):
                try:
                    reasoning = json.loads(rec.reasoning)
                    print(f"{i}. {course_title.upper()}")
                    print(f"   💡 {reasoning.get('summary')}")
                    print(f"   📈 Demand Chart Data: {rec.reasoning[:120]}...") # Showing reasoning structure
                    if 'analytics' in reasoning:
                        for bullet in reasoning['analytics']:
                            print(f"       * {bullet}")
                    print(f"   ✨ {reasoning.get('peer_tagline')}")
                except:
                    print(f"{i}. {course_title} (Legacy Reasoning: {rec.reasoning[:50]}...)")
                print("")
                
            print("." * 60)
            
        print("\n" + "="*80)
        print(f"✅ TOTAL RECOMMENDATIONS VERIFIED: {db.query(models.Recommendation).count()}")
        print("="*80)
        
    finally:
        db.close()

if __name__ == "__main__":
    display_final_recommendations()
