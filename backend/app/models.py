from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """User model for instructors and students"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, nullable=False)  # 'instructor' or 'student'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    courses = relationship("Course", back_populates="instructor")
    questions = relationship("Question", back_populates="student")


class Course(Base):
    """Course model"""
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    course_code = Column(String, nullable=False)
    term = Column(String, nullable=False)
    instructor_id = Column(Integer, ForeignKey("users.id"))
    is_published = Column(Boolean, default=False)

    # Extracted syllabus fields
    office_hours = Column(String)
    instructor_email = Column(String)
    location = Column(String)
    late_policy = Column(Text)

    # Course policies
    allowed_topics = Column(JSON)  # List of allowed topics
    disallowed_topics = Column(JSON)  # List of disallowed topics
    custom_policy_notes = Column(Text)

    # TA persona
    ta_persona = Column(String, default="policy-first")  # 'policy-first', 'friendly', 'scaffolded'

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    instructor = relationship("User", back_populates="courses")
    materials = relationship("Material", back_populates="course", cascade="all, delete-orphan")
    questions = relationship("Question", back_populates="course")


class Material(Base):
    """Course material model"""
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    filename = Column(String, nullable=False)
    material_type = Column(String, nullable=False)  # 'syllabus', 'lecture', 'assignment', 'transcript'
    file_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Processing status
    processing_status = Column(String, default="pending")  # 'pending', 'processing', 'completed', 'failed'

    # Lecture summarization
    summary = Column(Text)
    key_points = Column(JSON)
    practice_questions = Column(JSON)

    # Relationships
    course = relationship("Course", back_populates="materials")
    chunks = relationship("MaterialChunk", back_populates="material", cascade="all, delete-orphan")


class MaterialChunk(Base):
    """Chunked and embedded material"""
    __tablename__ = "material_chunks"

    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    page_number = Column(Integer)

    # Embedding stored as JSON array
    embedding = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    material = relationship("Material", back_populates="chunks")


class Question(Base):
    """Student question and answer log"""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    question_text = Column(Text, nullable=False)
    answer_text = Column(Text)

    # Citations and sources
    sources = Column(JSON)  # List of {material_name, page, snippet}

    # Metadata
    is_refusal = Column(Boolean, default=False)  # True if policy violation
    refusal_reason = Column(String)
    difficulty_level = Column(String)  # 'beginner', 'standard'

    # Topic clustering
    detected_topic = Column(String)

    asked_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    course = relationship("Course", back_populates="questions")
    student = relationship("User", back_populates="questions")


class CoverageGap(Base):
    """Coverage check results"""
    __tablename__ = "coverage_gaps"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    gap_description = Column(Text, nullable=False)
    example_questions = Column(JSON)  # List of questions that revealed this gap
    severity = Column(String)  # 'high', 'medium', 'low'
    identified_at = Column(DateTime, default=datetime.utcnow)
