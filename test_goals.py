import requests
import json

URL = "http://localhost:8000"
STUDENT_ID = "test-student-123"

from market_engine.database import SessionLocal
from market_engine import models

def test_set_goal():
    print(f"Testing Set Goal for {STUDENT_ID}...")
    
    # Pre-requisite: Create Dummy Student
    db = SessionLocal()
    try:
        student = db.query(models.Student).filter_by(id=STUDENT_ID).first()
        if not student:
            print("Creating dummy student...")
            from datetime import datetime
            student = models.Student(
                id=STUDENT_ID, 
                clerk_user_id=f"clerk_{STUDENT_ID}",
                updated_at=datetime.now(),
                created_at=datetime.now()
            )
            db.add(student)
            db.commit()
    except Exception as e:
        print(f"DB Error: {e}")
    finally:
        db.close()

    payload = {
        "target_role": "Data Scientist",
        "target_income": 120000.0
    }
    
    try:
        response = requests.post(f"{URL}/student/{STUDENT_ID}/goal", json=payload)
        response.raise_for_status()
        print("Success:", response.json())
        
        # Verify update (mock test since we don't have a GET endpoint yet, but response confirms)
        if response.json().get("role") == "Data Scientist":
            print("Verified: Role updated.")
        else:
            print("Verification Failed: Role mismatch")
            
    except Exception as e:
        print(f"Error: {e}")
        try:
           print(response.text)
        except:
           pass

if __name__ == "__main__":
    test_set_goal()
