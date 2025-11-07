from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role: str  # 'instructor' or 'student'


class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


# Course Schemas
class CourseCreate(BaseModel):
    name: str
    course_code: str
    term: str


class CourseUpdate(BaseModel):
    name: Optional[str] = None
    course_code: Optional[str] = None
    term: Optional[str] = None
    is_published: Optional[bool] = None
    office_hours: Optional[str] = None
    instructor_email: Optional[str] = None
    location: Optional[str] = None
    late_policy: Optional[str] = None
    allowed_topics: Optional[List[str]] = None
    disallowed_topics: Optional[List[str]] = None
    custom_policy_notes: Optional[str] = None
    ta_persona: Optional[str] = None


class CourseResponse(BaseModel):
    id: int
    name: str
    course_code: str
    term: str
    instructor_id: int
    is_published: bool
    office_hours: Optional[str]
    instructor_email: Optional[str]
    location: Optional[str]
    late_policy: Optional[str]
    allowed_topics: Optional[List[str]]
    disallowed_topics: Optional[List[str]]
    custom_policy_notes: Optional[str]
    ta_persona: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Material Schemas
class MaterialResponse(BaseModel):
    id: int
    course_id: int
    filename: str
    material_type: str
    uploaded_at: datetime
    processing_status: str
    summary: Optional[str]
    key_points: Optional[List[str]]
    practice_questions: Optional[List[Dict[str, str]]]

    class Config:
        from_attributes = True


# Question Schemas
class QuestionCreate(BaseModel):
    question_text: str
    difficulty_level: Optional[str] = "standard"


class QuestionResponse(BaseModel):
    id: int
    question_text: str
    answer_text: Optional[str]
    sources: Optional[List[Dict[str, Any]]]
    is_refusal: bool
    refusal_reason: Optional[str]
    asked_at: datetime

    class Config:
        from_attributes = True


# Chat Schemas
class ChatRequest(BaseModel):
    question: str
    course_id: int
    simplified: bool = False  # "I'm new to this topic" toggle


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    is_refusal: bool
    refusal_reason: Optional[str]
    follow_up_suggestions: List[str]
    quick_info: Optional[Dict[str, Any]]  # Office hours, late policy, etc.


# Simulator Schemas
class SimulatorRequest(BaseModel):
    course_id: int
    test_question: str


class SimulatorResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    persona_used: str
    would_refuse: bool


# Coverage Check Schemas
class CoverageCheckResponse(BaseModel):
    gaps: List[Dict[str, Any]]
    coverage_score: float
    recommendations: List[str]


# Analytics Schemas
class AnalyticsResponse(BaseModel):
    total_questions: int
    total_refusals: int
    refusal_rate: float
    top_topics: List[Dict[str, Any]]
    recent_qa: List[QuestionResponse]
    coverage_gaps: List[Dict[str, Any]]


# Study Pack Schemas
class StudyPackResponse(BaseModel):
    material_id: int
    summary: str
    key_points: List[str]
    practice_questions: List[Dict[str, str]]
    terms: List[str]
