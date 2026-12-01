
from fastapi import FastAPI, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from database import engine, Base, get_db
import models
import schemas


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student Grades API")


# ==========================================
# STUDENTS
# ==========================================

@app.post(
    "/students",
    response_model=schemas.StudentResponse,
    status_code=201
)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(models.Student).filter(
        models.Student.email == student.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    db_student = models.Student(**student.model_dump())

    db.add(db_student)

    try:
        db.commit()
        db.refresh(db_student)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    return db_student


@app.get(
    "/students",
    response_model=list[schemas.StudentResponse]
)
def get_students(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    name: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Student)

    if name:
        query = query.filter(
            models.Student.full_name.ilike(f"%{name}%")
        )

    return (
        query
        .order_by(models.Student.student_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.get(
    "/students/{student_id}",
    response_model=schemas.StudentResponse
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


@app.patch(
    "/students/{student_id}",
    response_model=schemas.StudentResponse
)
def update_student(
    student_id: int,
    student: schemas.StudentUpdate,
    db: Session = Depends(get_db)
):
    db_student = db.query(models.Student).filter(
        models.Student.student_id == student_id
    ).first()

    if db_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    update_data = student.model_dump(exclude_unset=True)

    for field in ("full_name", "email"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    if "email" in update_data:
        existing = db.query(models.Student).filter(
            models.Student.email == update_data["email"],
            models.Student.student_id != student_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    for key, value in update_data.items():
        setattr(db_student, key, value)

    try:
        db.commit()
        db.refresh(db_student)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    return db_student


@app.delete(
    "/students/{student_id}",
    status_code=204
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.query(models.Grade).filter(
        models.Grade.student_id == student_id
    ).delete(synchronize_session=False)

    db.delete(student)
    db.commit()

    return Response(status_code=204)


# ==========================================
# COURSES
# ==========================================

@app.post(
    "/courses",
    response_model=schemas.CourseResponse,
    status_code=201
)
def create_course(
    course: schemas.CourseCreate,
    db: Session = Depends(get_db)
):
    db_course = models.Course(**course.model_dump())

    db.add(db_course)
    db.commit()
    db.refresh(db_course)

    return db_course


@app.get(
    "/courses",
    response_model=list[schemas.CourseResponse]
)
def get_courses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return (
        db.query(models.Course)
        .order_by(models.Course.course_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.get(
    "/courses/{course_id}",
    response_model=schemas.CourseResponse
)
def get_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(
        models.Course.course_id == course_id
    ).first()

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    return course


@app.patch(
    "/courses/{course_id}",
    response_model=schemas.CourseResponse
)
def update_course(
    course_id: int,
    course: schemas.CourseUpdate,
    db: Session = Depends(get_db)
):
    db_course = db.query(models.Course).filter(
        models.Course.course_id == course_id
    ).first()

    if db_course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    update_data = course.model_dump(exclude_unset=True)

    for field in ("course_name", "instructor_name", "credits"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    for key, value in update_data.items():
        setattr(db_course, key, value)

    db.commit()
    db.refresh(db_course)

    return db_course


@app.delete(
    "/courses/{course_id}",
    status_code=204
)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(
        models.Course.course_id == course_id
    ).first()

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    existing_grades = db.query(models.Grade).filter(
        models.Grade.course_id == course_id
    ).first()

    if existing_grades:
        raise HTTPException(
            status_code=409,
            detail="Course has grades; delete them first"
        )

    db.delete(course)
    db.commit()

    return Response(status_code=204)


# ==========================================
# GRADES
# ==========================================

@app.post(
    "/grades",
    response_model=schemas.GradeResponse,
    status_code=201
)
def create_grade(
    grade: schemas.GradeCreate,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.student_id == grade.student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=400,
            detail="Student does not exist"
        )

    course = db.query(models.Course).filter(
        models.Course.course_id == grade.course_id
    ).first()

    if course is None:
        raise HTTPException(
            status_code=400,
            detail="Course does not exist"
        )

    existing = db.query(models.Grade).filter(
        models.Grade.student_id == grade.student_id,
        models.Grade.course_id == grade.course_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Grade for this student and course already exists"
        )

    db_grade = models.Grade(**grade.model_dump())

    db.add(db_grade)

    try:
        db.commit()
        db.refresh(db_grade)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Grade already exists or related record is invalid"
        )

    return db_grade


@app.get(
    "/students/{student_id}/grades",
    response_model=list[schemas.GradeResponse]
)
def get_student_grades(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return (
        db.query(models.Grade)
        .filter(models.Grade.student_id == student_id)
        .order_by(models.Grade.grade_id)
        .all()
    )


@app.patch(
    "/grades/{grade_id}",
    response_model=schemas.GradeResponse
)
def update_grade(
    grade_id: int,
    grade: schemas.GradeUpdate,
    db: Session = Depends(get_db)
):
    db_grade = db.query(models.Grade).filter(
        models.Grade.grade_id == grade_id
    ).first()

    if db_grade is None:
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )

    update_data = grade.model_dump(exclude_unset=True)
    if "grade" in update_data and update_data["grade"] is not None:
        db_grade.grade = update_data["grade"]

    db.commit()
    db.refresh(db_grade)

    return db_grade


@app.delete(
    "/grades/{grade_id}",
    status_code=204
)
def delete_grade(
    grade_id: int,
    db: Session = Depends(get_db)
):
    grade = db.query(models.Grade).filter(
        models.Grade.grade_id == grade_id
    ).first()

    if grade is None:
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )

    db.delete(grade)
    db.commit()

    return Response(status_code=204)


# ==========================================
# REPORTS
# ==========================================

@app.get(
    "/reports/student-averages",
    response_model=list[schemas.StudentAverage]
)
def get_student_averages(
    db: Session = Depends(get_db)
):
    rows = (
        db.query(
            models.Student.student_id,
            models.Student.full_name,
            func.round(
                func.avg(models.Grade.grade), 2
            ).label("average_grade"),
            func.count(
                models.Grade.grade_id
            ).label("courses_taken")
        )
        .join(
            models.Grade,
            models.Grade.student_id == models.Student.student_id
        )
        .group_by(
            models.Student.student_id,
            models.Student.full_name
        )
        .order_by(models.Student.student_id)
        .all()
    )

    return rows


@app.get(
    "/reports/course-averages",
    response_model=list[schemas.CourseAverage]
)
def get_course_averages(
    db: Session = Depends(get_db)
):
    rows = (
        db.query(
            models.Course.course_id,
            models.Course.course_name,
            func.round(
                func.avg(models.Grade.grade), 2
            ).label("average_grade"),
            func.count(
                models.Grade.grade_id
            ).label("students_graded")
        )
        .join(
            models.Grade,
            models.Grade.course_id == models.Course.course_id
        )
        .group_by(
            models.Course.course_id,
            models.Course.course_name
        )
        .order_by(models.Course.course_id)
        .all()
    )

    return rows
