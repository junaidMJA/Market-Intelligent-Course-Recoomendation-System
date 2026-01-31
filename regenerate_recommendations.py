"""
RECOMMENDATION REGENERATION SCRIPT
===================================
Run this script AFTER adding new students, goals, or enrollments to generate
personalized course recommendations for all students in the database.

This script:
1. Fetches all students from the database
2. Generates role-specific, market-driven recommendations
3. Tracks unmet demand for instructors
4. Includes demand trajectory charts for frontend visualization

Usage:
    python regenerate_recommendations.py

Environment Variables Required:
    - DATABASE_URL: PostgreSQL connection string
    - OPENAI_API_KEY: For AI reasoning generation
"""

from market_engine.database import SessionLocal
from market_engine import models
from market_engine.services.recommendation import generate_recommendations
import json
import time

def regenerate_all_recommendations():
    """
    Generates fresh recommendations for all students in the database.
    """
    db = SessionLocal()
    try:
        # Fetch all students
        students = db.query(models.Student).all()
        total_students = len(students)
        
        print("="*70)
        print(f"🎯 REGENERATING RECOMMENDATIONS FOR {total_students} STUDENTS")
        print("="*70)
        
        if total_students == 0:
            print("⚠️ No students found in database. Add students first.")
            return
        
        successful = 0
        failed = 0
        
        for idx, student in enumerate(students, 1):
            # Get student goal for display
            goal = db.query(models.StudentGoal).filter_by(studentId=student.id).first()
            role = goal.targetRole if goal else "No Goal Set"
            
            print(f"\n[{idx}/{total_students}] Student: {student.clerk_user_id}")
            print(f"    Target Role: {role}")
            
            try:
                # Generate recommendations
                recommendations = generate_recommendations(db, student.id)
                
                if recommendations:
                    print(f"    ✅ Generated {len(recommendations)} recommendations")
                    successful += 1
                    
                    # Display summary of top recommendation
                    top_rec = recommendations[0]
                    print(f"    📚 Top Course: {top_rec['title']}")
                    print(f"    📊 Relevance Score: {top_rec['score']}")
                else:
                    print(f"    ⚠️ No recommendations generated (check course vectors)")
                    failed += 1
                    
            except Exception as e:
                print(f"    ❌ Error: {e}")
                failed += 1
                continue
        
        print("\n" + "="*70)
        print("📊 REGENERATION SUMMARY")
        print("="*70)
        print(f"✅ Successful: {successful}/{total_students}")
        print(f"❌ Failed: {failed}/{total_students}")
        
        # Show unmet demand statistics
        unmet_count = db.query(models.CourseDemand).count()
        if unmet_count > 0:
            print(f"\n💡 Unmet Demand Tracked: {unmet_count} skill gaps identified")
            print("   Instructors can query CourseDemand table for course creation opportunities.")
        
        print("="*70)
        
    finally:
        db.close()

def show_sample_recommendation():
    """
    Displays a detailed sample recommendation for verification.
    """
    db = SessionLocal()
    try:
        # Get a recommendation with full details
        rec = db.query(models.Recommendation).first()
        if not rec:
            print("No recommendations found. Run regeneration first.")
            return
        
        course = db.query(models.Course).filter_by(id=rec.courseId).first()
        student = db.query(models.Student).filter_by(id=rec.studentId).first()
        
        print("\n" + "="*70)
        print("📋 SAMPLE RECOMMENDATION (for verification)")
        print("="*70)
        print(f"Student: {student.clerk_user_id}")
        print(f"Course: {course.title}")
        print(f"Score: {rec.score}")
        print(f"\nReasoning Structure:")
        
        reasoning = json.loads(rec.reasoning)
        print(f"  Summary: {reasoning.get('summary')}")
        print(f"\n  Analytics:")
        for bullet in reasoning.get('analytics', []):
            print(f"    • {bullet}")
        print(f"\n  Social Proof: {reasoning.get('peer_tagline')}")
        
        if 'demand_chart' in reasoning:
            print(f"\n  Demand Chart Data:")
            for point in reasoning['demand_chart']:
                print(f"    {point['month']}: {point['jobs']} jobs")
        
        print("="*70)
        
    finally:
        db.close()

def main():
    start_time = time.time()
    
    # Regenerate all recommendations
    regenerate_all_recommendations()
    
    # Show a sample for verification
    show_sample_recommendation()
    
    elapsed = time.time() - start_time
    print(f"\n⏱️ Total time: {elapsed:.2f} seconds")
    print("✅ RECOMMENDATION REGENERATION COMPLETE")

if __name__ == "__main__":
    main()
