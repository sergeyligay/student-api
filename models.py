from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey, func
from database import Base
class Student(Base):
    __tablename__ = "students"
    student_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    birth_date = Column(Date, nullable=True)
    enrollment_date = Column(Date, server_default=func.current_date())
class Course(Base):
    __tablename__ = "courses"
    course_id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String, nullable=False)
    instructor_name = Column(String, nullable=False)
    credits = Column(Integer, nullable=False)
class Grade(Base):
    __tablename__ = "grades"
    grade_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.student_id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.course_id"), nullable=False)
    grade = Column(Numeric(5, 2), nullable=False)