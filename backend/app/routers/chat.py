import logging
import traceback
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Course, Question
from app.schemas import ChatRequest, ChatResponse
from app.auth import get_current_student
from app.services.claude_service import claude_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
def ask_question(
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    """Ask a question to the course AI TA (student only)"""
    
    logger.info(f"Received chat request from user {current_user.id} for course {chat_request.course_id}")
    logger.info(f"Question: {chat_request.question[:100]}...")

    # Verify course is published
    course = db.query(Course).filter(Course.id == chat_request.course_id).first()
    if not course:
        logger.error(f"Course {chat_request.course_id} not found")
        raise HTTPException(status_code=404, detail="Course not found")

    if not course.is_published:
        logger.warning(f"Course {chat_request.course_id} is not published")
        raise HTTPException(status_code=403, detail="Course not available")

    # Generate answer using Claude
    try:
        logger.info(f"Calling Claude service to generate answer...")
        result = claude_service.generate_answer(
            question=chat_request.question,
            course_id=chat_request.course_id,
            db=db,
            simplified=chat_request.simplified
        )

        # Log the Q&A
        question_log = Question(
            course_id=chat_request.course_id,
            student_id=current_user.id,
            question_text=chat_request.question,
            answer_text=result["answer"],
            sources=result["sources"],
            is_refusal=result["is_refusal"],
            refusal_reason=result["refusal_reason"],
            difficulty_level="beginner" if chat_request.simplified else "standard"
        )
        db.add(question_log)
        db.commit()

        # Add quick info from syllabus
        quick_info = None
        if course.office_hours or course.late_policy:
            quick_info = {
                "office_hours": course.office_hours,
                "instructor_email": course.instructor_email,
                "late_policy": course.late_policy
            }

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            is_refusal=result["is_refusal"],
            refusal_reason=result["refusal_reason"],
            follow_up_suggestions=result["follow_up_suggestions"],
            quick_info=quick_info
        )

    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        logger.error(f"Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")
