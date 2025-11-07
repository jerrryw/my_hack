from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Course, Question
from app.schemas import ChatRequest, ChatResponse
from app.auth import get_current_student
from app.services.claude_service import claude_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
def ask_question(
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    """Ask a question to the course AI TA (student only)"""

    # Verify course is published
    course = db.query(Course).filter(Course.id == chat_request.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if not course.is_published:
        raise HTTPException(status_code=403, detail="Course not available")

    # Generate answer using Claude
    try:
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
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")
