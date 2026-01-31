from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON, Table, DECIMAL, Boolean, ARRAY
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime
import uuid

# Helper for UUIDs
def generate_uuid():
    return str(uuid.uuid4())

# Many-to-Many relationship between Courses and Categories (Prisma Implicit)
course_category = Table(
    "_CategoryToCourse",
    Base.metadata,
    Column("A", String, ForeignKey("Category.id"), primary_key=True),
    Column("B", String, ForeignKey("Course.id"), primary_key=True)
)

class Student(Base):
    __tablename__ = "Student"
    id = Column(String, primary_key=True, default=generate_uuid)
    clerk_user_id = Column(String, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    interests = Column(ARRAY(String), default=[])
    enrollments = relationship("Enrollment", back_populates="student")
    goals = relationship("StudentGoal", back_populates="student")
    reviews = relationship("CourseReview", back_populates="student")

class Instructor(Base):
    __tablename__ = "Instructor"
    id = Column(String, primary_key=True, default=generate_uuid)
    clerk_user_id = Column(String, unique=True)
    total_courses = Column(Integer, default=0)
    enrolled_students = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    courses = relationship("Course", back_populates="instructor")

class Course(Base):
    __tablename__ = "Course"
    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String)
    description = Column(String)
    short_description = Column(String)
    tags = Column(JSON)
    skill_level = Column(String) # SkillLevel Enum
    rating = Column(Float, default=0.0)
    total_lectures = Column(Integer, default=0)
    instructorId = Column(String, ForeignKey("Instructor.id"))
    
    instructor = relationship("Instructor", back_populates="courses")
    enrollments = relationship("Enrollment", back_populates="course")
    reviews = relationship("CourseReview", back_populates="course")
    categories = relationship("Category", secondary=course_category, back_populates="courses")
    courseVector = relationship("CourseVector", back_populates="course", uselist=False)

class CourseVector(Base):
    __tablename__ = "CourseVector"
    id = Column(String, primary_key=True, default=generate_uuid)
    courseId = Column(String, ForeignKey("Course.id"), unique=True)
    vector = Column(JSON) # [0.1, 0.2, ...]
    keywords = Column(JSON) # ["React", "State Management"]
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    course = relationship("Course", back_populates="courseVector")

class Category(Base):
    __tablename__ = "Category"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String)
    courses = relationship("Course", secondary=course_category, back_populates="categories")

class Enrollment(Base):
    __tablename__ = "Enrollment"
    id = Column(String, primary_key=True, default=generate_uuid)
    courseId = Column(String, ForeignKey("Course.id"))
    studentId = Column(String, ForeignKey("Student.id"))
    progress = Column(Integer, default=0)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    course = relationship("Course", back_populates="enrollments")
    student = relationship("Student", back_populates="enrollments")

class JobPost(Base):
    __tablename__ = "JobPost"
    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String)
    company = Column(String)
    description = Column(String)
    skills = Column(JSON)
    salaryMin = Column(Float)
    salaryMax = Column(Float)
    location = Column(String)
    source = Column(String)
    postedAt = Column(DateTime)
    createdAt = Column(DateTime, default=datetime.utcnow)

class MarketTrend(Base):
    __tablename__ = "MarketTrend"
    id = Column(String, primary_key=True, default=generate_uuid)
    skillName = Column(String, unique=True)
    # roleCategory = Column(String) # Not in current DB schema
    demandScore = Column(Float)
    jobCount = Column(Integer)
    avgSalary = Column(Float)
    history = Column(JSON)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class StudentGoal(Base):
    __tablename__ = "StudentGoal"
    id = Column(String, primary_key=True, default=generate_uuid)
    studentId = Column(String, ForeignKey("Student.id"))
    targetRole = Column(String)
    targetIncome = Column(Float)
    createdAt = Column(DateTime, default=datetime.utcnow)
    student = relationship("Student", back_populates="goals")

class CourseReview(Base):
    __tablename__ = "CourseReview"
    id = Column(String, primary_key=True, default=generate_uuid)
    courseId = Column(String, ForeignKey("Course.id"))
    studentId = Column(String, ForeignKey("Student.id"))
    review = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    course = relationship("Course", back_populates="reviews")
    student = relationship("Student", back_populates="reviews")

class CourseDemand(Base):
    __tablename__ = "CourseDemand"
    id = Column(String, primary_key=True, default=generate_uuid)
    topic = Column(String)
    requestCount = Column(Integer, default=1)
    avgSalary = Column(Float)
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Recommendation(Base):
    __tablename__ = "Recommendation"
    id = Column(String, primary_key=True, default=generate_uuid)
    studentId = Column(String, ForeignKey("Student.id"))
    courseId = Column(String, ForeignKey("Course.id"))
    score = Column(Float)
    reasoning = Column(String)
    createdAt = Column(DateTime, default=datetime.utcnow)
