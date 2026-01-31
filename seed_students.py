from market_engine.database import SessionLocal
from market_engine import models
import uuid

def seed_students():
    db = SessionLocal()
    print("Seeding 10 Students with diverse goals and interests...")
    
    # 1. Clear existing test data if needed (optional, but good for clean state)
    # db.query(models.StudentGoal).delete()
    # db.query(models.Student).delete()
    # db.commit()

    student_data = [
        {
            "role": "Full Stack Developer",
            "interests": ["React", "Node.js", "Web Architecture"],
            "income": 120000
        },
        {
            "role": "Data Scientist",
            "interests": ["Python", "Machine Learning", "Statistics"],
            "income": 130000
        },
        {
            "role": "Cybersecurity Analyst",
            "interests": ["Network Security", "Ethical Hacking", "Linux"],
            "income": 110000
        },
        {
            "role": "Digital Marketing Manager",
            "interests": ["SEO", "Content Strategy", "Social Media"],
            "income": 95000
        },
        {
            "role": "UI/UX Designer",
            "interests": ["Figma", "Design Systems", "User Research"],
            "income": 105000
        },
        {
            "role": "Financial Analyst",
            "interests": ["Excel", "Stock Market", "Investment Banking"],
            "income": 115000
        },
        {
            "role": "Project Manager",
            "interests": ["Agile", "Scrum", "Team Leadership"],
            "income": 125000
        },
        {
            "role": "Cloud Architect",
            "interests": ["AWS", "Kubernetes", "DevOps"],
            "income": 140000
        },
        {
            "role": "Health & Wellness Coach",
            "interests": ["Nutrition", "Yoga", "Mental Health"],
            "income": 70000
        },
        {
            "role": "Mobile App Developer",
            "interests": ["Flutter", "Dart", "Mobile UX"],
            "income": 115000
        }
    ]

    for i, data in enumerate(student_data):
        student_id = str(uuid.uuid4())
        clerk_id = f"clerk_user_{i+1}"
        
        # Create Student
        student = models.Student(
            id=student_id,
            clerk_user_id=clerk_id,
            interests=data["interests"]
        )
        db.add(student)
        
        # Create Goal
        goal = models.StudentGoal(
            studentId=student_id,
            targetRole=data["role"],
            targetIncome=data["income"]
        )
        db.add(goal)
        
    db.commit()
    db.close()
    print("Successfully seeded 10 students and their goals.")

if __name__ == "__main__":
    seed_students()
