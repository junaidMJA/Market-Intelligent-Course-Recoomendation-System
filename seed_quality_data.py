import random
from market_engine.database import SessionLocal
from market_engine import models
import uuid

def seed_quality_data():
    db = SessionLocal()
    print("Seeding Quality Data (Ratings, Reviews, Enrollments)...")
    
    courses = db.query(models.Course).all()
    instructors = db.query(models.Instructor).all()
    students = db.query(models.Student).all()
    
    if not courses:
        print("No courses found to seed quality data.")
        return

    # 1. Update Instructors with high ratings
    print(f"Updating {len(instructors)} instructors...")
    for inst in instructors:
        inst.rating = round(random.uniform(4.0, 5.0), 1)
        inst.enrolled_students = random.randint(500, 5000)
    
    # 2. Update Courses with ratings and simulated high enrollment
    print(f"Updating {len(courses)} courses...")
    for course in courses:
        # Give 70% of courses a rating between 3.5 and 5.0
        if random.random() < 0.7:
            course.rating = round(random.uniform(3.5, 5.0), 1)
        else:
            # 30% are "new" or lower rated
            course.rating = round(random.uniform(0.0, 3.4), 1)
            
        # Ensure some courses explicitly passed the Step 7 filter (> 4.0)
        if random.random() < 0.3:
            course.rating = round(random.uniform(4.1, 5.0), 1)

    # 3. Create dummy reviews and enrollments for top courses
    # We'll pick 100 courses to have "high volume"
    top_courses = random.sample(courses, min(100, len(courses)))
    
    review_texts = [
        "Excellent course! Very clear and concise.",
        "Great depth and real-world examples.",
        "Exactly what I needed for my career transition.",
        "The instructor is very knowledgeable and explains complex topics easily.",
        "Five stars! Highly recommend this to anyone starting out.",
        "Good course, but some parts were a bit slow.",
        "Very practical assignments. I learned a lot."
    ]

    print("Creating reviews and enrollments...")
    for course in top_courses:
        # Add 5-10 reviews from random students
        num_reviews = random.randint(5, 10)
        reviewers = random.sample(students, min(num_reviews, len(students)))
        
        for student in reviewers:
            # Check if review exists
            existing_rev = db.query(models.CourseReview).filter_by(studentId=student.id, courseId=course.id).first()
            if not existing_rev:
                review = models.CourseReview(
                    id=str(uuid.uuid4()),
                    courseId=course.id,
                    studentId=student.id,
                    review=random.choice(review_texts)
                )
                db.add(review)
            
            # Ensure they are enrolled too
            existing_enr = db.query(models.Enrollment).filter_by(studentId=student.id, courseId=course.id).first()
            if not existing_enr:
                enrollment = models.Enrollment(
                    id=str(uuid.uuid4()),
                    studentId=student.id,
                    courseId=course.id,
                    progress=random.randint(0, 100)
                )
                db.add(enrollment)

    db.commit()
    db.close()
    print("Quality Data Seeding Complete.")

if __name__ == "__main__":
    seed_quality_data()
