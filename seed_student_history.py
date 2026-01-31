from market_engine.database import SessionLocal
from market_engine import models
import uuid
import random
from sqlalchemy import or_

def seed_complex_profiles():
    db = SessionLocal()
    print("Seeding 10 Non-IT Student Profiles and History for ALL students...")
    
    # Define 10 Non-IT profiles
    non_it_data = [
        {"role": "Financial Analyst", "interests": ["Finance", "Investment", "Excel", "Banking"]},
        {"role": "Digital Marketing Manager", "interests": ["Marketing", "SEO", "Social Media", "Advertising"]},
        {"role": "HR Manager", "interests": ["Human Resources", "Recruitment", "Employee", "Management"]},
        {"role": "Civil Engineer", "interests": ["Construction", "Architecture", "Engineering", "AutoCAD"]},
        {"role": "Healthcare Administrator", "interests": ["Health", "Hospital", "Medicine", "Clinic"]},
        {"role": "Content Creator", "interests": ["Video", "Writing", "Design", "Editing"]},
        {"role": "Sales Executive", "interests": ["Sales", "Business", "Negotiation", "CRM"]},
        {"role": "Education Specialist", "interests": ["Teaching", "Learning", "Pedagogy", "Education"]},
        {"role": "Supply Chain Analyst", "interests": ["Logistics", "Operations", "Procurement", "Supply"]},
        {"role": "Mechanical Engineer", "interests": ["Robotics", "Manufacturing", "Energy", "Mechanical"]}
    ]

    # 1. Create the new non-IT students
    new_student_ids = []
    for i, data in enumerate(non_it_data):
        student_id = str(uuid.uuid4())
        clerk_id = f"clerk_non_it_{i+1}"
        
        # Check if exists
        existing_student = db.query(models.Student).filter_by(clerk_user_id=clerk_id).first()
        if existing_student:
            print(f"Student {clerk_id} already exists. Skipping creation.")
            new_student_ids.append(existing_student.id)
            continue

        student = models.Student(
            id=student_id,
            clerk_user_id=clerk_id,
            interests=data["interests"]
        )
        db.add(student)
        
        goal = models.StudentGoal(
            studentId=student_id,
            targetRole=data["role"],
            targetIncome=random.randint(50000, 150000)
        )
        db.add(goal)
        new_student_ids.append(student_id)
    
    db.commit()
    print(f"Created {len(new_student_ids)} new non-IT students.")

    # 2. Add history for ALL students (existing IT + new Non-IT)
    all_students = db.query(models.Student).all()
    
    for student in all_students:
        print(f"Assigning history to student: {student.clerk_user_id}")
        
        # Determine relevant vs irrelevant
        # We will pick 2 relevant courses and 1 irrelevant (completed)
        
        # Relevant keywords from interests
        interests = student.interests if student.interests else []
        
        # Find relevant courses
        relevant_courses = []
        if interests:
            query = or_(*[models.Course.title.ilike(f"%{i}%") for i in interests[:2]])
            relevant_courses = db.query(models.Course).filter(query).limit(2).all()
        
        # If not enough relevant, pick any
        if len(relevant_courses) < 2:
            extra = db.query(models.Course).limit(2).all()
            relevant_courses.extend(extra)
            relevant_courses = relevant_courses[:2]
            
        # Find 1 completely irrelevant course (random offset)
        total_courses = db.query(models.Course).count()
        if total_courses > 5:
            random_offset = random.randint(0, total_courses - 5)
            irrelevant_course = db.query(models.Course).offset(random_offset).first()
        else:
            irrelevant_course = db.query(models.Course).first()

        # Add to Enrollment
        history_courses = list(set(relevant_courses + [irrelevant_course]))
        
        for course in history_courses:
            if not course: continue
            
            # Check if already enrolled
            existing = db.query(models.Enrollment).filter_by(studentId=student.id, courseId=course.id).first()
            if not existing:
                enrollment = models.Enrollment(
                    id=str(uuid.uuid4()),
                    studentId=student.id,
                    courseId=course.id,
                    progress=100  # Mark as COMPLETED
                )
                db.add(enrollment)
                
    db.commit()
    db.close()
    print("History Seeding Complete.")

if __name__ == "__main__":
    seed_complex_profiles()
