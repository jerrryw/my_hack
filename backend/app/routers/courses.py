from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Course, Material
from app.schemas import CourseCreate, CourseUpdate, CourseResponse, MaterialResponse
from app.auth import get_current_instructor, get_current_user
from app.services.ingestion import ingestion_service
from app.services.claude_service import claude_service
import os
import shutil

router = APIRouter(prefix="/courses", tags=["courses"])

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/", response_model=CourseResponse)
def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Create a new course (instructor only)"""
    db_course = Course(
        name=course.name,
        course_code=course.course_code,
        term=course.term,
        instructor_id=current_user.id
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course


@router.get("/", response_model=List[CourseResponse])
def list_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List courses - instructors see their courses, students see published courses"""
    if current_user.role == "instructor":
        courses = db.query(Course).filter(Course.instructor_id == current_user.id).all()
    else:
        courses = db.query(Course).filter(Course.is_published == True).all()
    return courses


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get course details"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check access
    if current_user.role == "instructor" and course.instructor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "student" and not course.is_published:
        raise HTTPException(status_code=403, detail="Course not published")

    return course


@router.patch("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_update: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Update course settings (instructor only)"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if course.instructor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Update fields
    for field, value in course_update.model_dump(exclude_unset=True).items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)
    return course


@router.post("/{course_id}/materials", response_model=MaterialResponse)
async def upload_material(
    course_id: int,
    file: UploadFile = File(...),
    material_type: str = "lecture",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Upload course material (instructor only)"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if course.instructor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Save file
    file_path = os.path.join(UPLOAD_DIR, f"{course_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create material record
    material = Material(
        course_id=course_id,
        filename=file.filename,
        material_type=material_type,
        file_path=file_path
    )
    db.add(material)
    db.commit()
    db.refresh(material)

    # Trigger ingestion pipeline
    try:
        ingestion_service.process_material(material.id, file_path, course_id, db)

        # If syllabus, extract fields
        if material_type == "syllabus":
            # Read syllabus chunks
            chunks = material.chunks
            syllabus_text = "\n".join([chunk.chunk_text for chunk in chunks[:5]])
            claude_service.extract_syllabus_fields(syllabus_text, course_id, db)

    except Exception as e:
        material.processing_status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

    db.refresh(material)
    return material


@router.get("/{course_id}/materials", response_model=List[MaterialResponse])
def list_materials(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List course materials"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check access
    if current_user.role == "instructor" and course.instructor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "student" and not course.is_published:
        raise HTTPException(status_code=403, detail="Course not published")

    materials = db.query(Material).filter(Material.course_id == course_id).all()
    return materials


@router.post("/{course_id}/publish")
def publish_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Publish course to make it available to students"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if course.instructor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    course.is_published = True
    db.commit()
    return {"message": "Course published successfully"}
