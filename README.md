Student Grades API

A REST API for managing students, courses, and grades, built with FastAPI, SQLAlchemy, and PostgreSQL.

Features

* Create, read, update, and delete students.
* Create, read, update, and delete courses.
* Add, update, and delete student grades.
* Prevent duplicate student emails.
* Prevent duplicate grades for the same student and course.
* Validate grades between 0 and 100.
* Generate student and course average reports.
* Pagination and student name filtering.

Technologies

* Python
* FastAPI
* SQLAlchemy
* PostgreSQL
* Pydantic
* Pytest

Setup

1. Install the dependencies:
    pip install -r requirements.txt
2. Create a .env file in the project folder:
    DATABASE_URL=postgresql+psycopg2://postgres:dev@localhost:5432/school
3. Make sure PostgreSQL is running and the database school exists.
4. Start the API:
    uvicorn main:app --reload
5. Open the API documentation:
    http://127.0.0.1:8000/docs

Run Tests

pytest -v test_grades_api.py

Database

The student_grades.sql file contains the SQL commands to create the required tables.

Design Decisions

* Deleting a student also deletes their associated grades.
* Deleting a course is prevented when grades are associated with it.
* Partial updates are implemented using PATCH requests.
* For a real school system, I would prefer soft deletion instead of permanently deleting students and courses. This would preserve historical academic records, prevent accidental data loss, and allow administrators to maintain accurate student histories. Courses with existing grades should not be deleted because those grades are important academic records.
