from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, Question, Material
from app.auth import get_current_instructor
from app.schemas import (
    SimulatorRequest,
    SimulatorResponse,
    CoverageCheckResponse,
    AnalyticsResponse,
    StudyPackResponse,
    QuestionResponse
)
from app.services.claude_service import claude_service

router = APIRouter(prefix="/instructor", tags=["instructor"])


@router.post("/simulator", response_model=SimulatorResponse)
def test_ta_simulator(
    request: SimulatorRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Test how the TA would respond to a question (simulator console)"""

    try:
        result = claude_service.generate_answer(
            question=request.test_question,
            course_id=request.course_id,
            db=db,
            is_simulation=True
        )

        return SimulatorResponse(
            answer=result["answer"],
            sources=result["sources"],
            persona_used="policy-first",  # Get from course
            would_refuse=result["is_refusal"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in simulator: {str(e)}")


@router.get("/courses/{course_id}/coverage-check", response_model=CoverageCheckResponse)
def check_coverage(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Check for coverage gaps between questions and materials"""

    try:
        result = claude_service.perform_coverage_check(course_id, db)
        return CoverageCheckResponse(
            gaps=result["gaps"],
            coverage_score=result["coverage_score"],
            recommendations=result["recommendations"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in coverage check: {str(e)}")


@router.post("/materials/{material_id}/study-pack", response_model=StudyPackResponse)
def generate_study_pack(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Generate study pack for a lecture/material"""

    try:
        result = claude_service.generate_study_pack(material_id, db)
        return StudyPackResponse(
            material_id=material_id,
            summary=result.get("summary", ""),
            key_points=result.get("key_points", []),
            practice_questions=result.get("practice_questions", []),
            terms=result.get("terms", [])
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating study pack: {str(e)}")


@router.get("/courses/{course_id}/analytics", response_model=AnalyticsResponse)
def get_analytics(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_instructor)
):
    """Get analytics dashboard data for a course"""

    # Get question stats
    total_questions = db.query(func.count(Question.id)).filter(
        Question.course_id == course_id
    ).scalar()

    total_refusals = db.query(func.count(Question.id)).filter(
        Question.course_id == course_id,
        Question.is_refusal == True
    ).scalar()

    refusal_rate = (total_refusals / total_questions) if total_questions > 0 else 0

    # Get recent Q&A
    recent_qa = db.query(Question).filter(
        Question.course_id == course_id
    ).order_by(Question.asked_at.desc()).limit(10).all()

    # Get top topics (placeholder - would need topic clustering)
    top_topics = [
        {"topic": "General Questions", "count": total_questions}
    ]

    # Get coverage gaps
    coverage_gaps = []

    return AnalyticsResponse(
        total_questions=total_questions,
        total_refusals=total_refusals,
        refusal_rate=refusal_rate,
        top_topics=top_topics,
        recent_qa=recent_qa,
        coverage_gaps=coverage_gaps
    )
