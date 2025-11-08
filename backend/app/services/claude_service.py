import json
import logging
import traceback
from typing import List, Dict, Any, Tuple
from openai import OpenAI
from sqlalchemy.orm import Session
from app.config import get_settings
from app.services.rag import rag_service
from app.services.prompts import prompt_templates
from app.models import Course, Question, CoverageGap, Material

logger = logging.getLogger(__name__)
settings = get_settings()


class ClaudeService:
    """Service for GPT AI interactions (kept name for compatibility)"""

    def __init__(self):
        api_key = settings.openai_api_key
        logger.info(f"Initializing GPT service with API key: {api_key[:15]}..." if api_key else "No API key found!")
        
        if not api_key or api_key in ["your_openai_api_key_here", "your_claude_api_key_here"]:
            logger.error("OpenAI API key is not set or is still the placeholder value!")
            logger.error("Please set OPENAI_API_KEY in your .env file")
        
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"  # Using GPT-4o-mini for cost efficiency
        logger.info(f"GPT service initialized with model: {self.model}")

    def detect_policy_violation(self, question: str, course_policies: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Check if question violates academic integrity policies
        Returns (is_violation, reason)
        """
        check_prompt = f"""Analyze this student question for potential academic integrity violations:

Question: "{question}"

Course policies:
- NO complete solutions to assignments/homework
- NO exam help
- NO writing code for students

Does this question ask for something that violates academic integrity?
Consider phrases like: "solve this for me", "write the code", "what's the answer to question X", "help with exam"

Respond with JSON: {{"is_violation": true/false, "reason": "explanation if violation"}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a policy violation detector. Respond only with valid JSON."},
                    {"role": "user", "content": check_prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )

            result = json.loads(response.choices[0].message.content)
            return result.get("is_violation", False), result.get("reason", "")
        except:
            # If parsing fails, be conservative and don't flag as violation
            return False, ""

    def generate_answer(
        self,
        question: str,
        course_id: int,
        db: Session,
        simplified: bool = False,
        is_simulation: bool = False
    ) -> Dict[str, Any]:
        """
        Generate answer using Claude with RAG
        """
        # Get course and policies
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise ValueError("Course not found")

        course_policies = {
            "custom_policy_notes": course.custom_policy_notes,
            "allowed_topics": course.allowed_topics or [],
            "disallowed_topics": course.disallowed_topics or []
        }

        # Check for policy violations
        is_violation, violation_reason = self.detect_policy_violation(question, course_policies)

        if is_violation:
            return {
                "answer": f"I can't help with that because it would violate academic integrity policies. {violation_reason}\n\nInstead, I recommend:\n- Reviewing the relevant lecture materials\n- Attending office hours\n- Working through practice problems on your own first",
                "sources": [],
                "is_refusal": True,
                "refusal_reason": violation_reason,
                "follow_up_suggestions": []
            }

        # Retrieve relevant context using RAG
        retrieved_chunks = rag_service.retrieve_relevant_chunks(question, course_id, db)

        # Check if we have sufficient material
        if not retrieved_chunks or retrieved_chunks[0]["similarity_score"] < 0.25:
            return {
                "answer": "I don't have enough information in the course materials to answer this question. Please check with your instructor or attend office hours for clarification.",
                "sources": [],
                "is_refusal": False,
                "refusal_reason": None,
                "follow_up_suggestions": ["Attend office hours", "Check the course syllabus"]
            }

        # Format context
        context = prompt_templates.format_context(retrieved_chunks)

        # Get system prompt based on persona
        system_prompt = prompt_templates.get_system_prompt(course.ta_persona, course_policies)

        # Create user prompt
        if is_simulation:
            user_prompt = prompt_templates.create_simulator_prompt(question, context)
        else:
            user_prompt = prompt_templates.create_student_prompt(question, context, simplified)

        # Call GPT
        try:
            logger.info(f"Making API call to GPT model: {self.model}")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            logger.info(f"GPT API call successful, response received")

            answer = response.choices[0].message.content

            # Extract sources
            sources = [
                {
                    "material_name": chunk["material_name"],
                    "page": chunk["page_number"],
                    "snippet": chunk["chunk_text"][:200] + "..."
                }
                for chunk in retrieved_chunks[:3]  # Top 3 sources
            ]

            # Generate follow-up suggestions
            follow_ups = self.generate_follow_ups(question, course.ta_persona)

            return {
                "answer": answer,
                "sources": sources,
                "is_refusal": False,
                "refusal_reason": None,
                "follow_up_suggestions": follow_ups
            }

        except Exception as e:
            logger.error(f"Error calling GPT API: {str(e)}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            raise Exception(f"Error generating answer: {str(e)}")

    def generate_follow_ups(self, question: str, persona: str) -> List[str]:
        """Generate contextual follow-up suggestions"""
        base_suggestions = [
            "Can you explain this differently?",
            "Can you give an example?",
            "Which lecture covers this?",
            "Is this going to be on the exam?"
        ]
        return base_suggestions[:3]

    def perform_coverage_check(self, course_id: int, db: Session) -> Dict[str, Any]:
        """
        Analyze questions vs materials to find coverage gaps
        """
        # Get recent questions
        questions = db.query(Question).filter(
            Question.course_id == course_id
        ).order_by(Question.asked_at.desc()).limit(50).all()

        # Get materials
        materials = db.query(Material).filter(Material.course_id == course_id).all()

        if not questions:
            return {
                "gaps": [],
                "coverage_score": 1.0,
                "recommendations": ["No student questions yet to analyze"]
            }

        # Prepare data for Claude
        question_texts = [q.question_text for q in questions]
        material_names = [f"{m.material_type}: {m.filename}" for m in materials]

        prompt = prompt_templates.create_coverage_check_prompt(question_texts, material_names)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an educational content analyzer."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.5
            )

            analysis = response.choices[0].message.content

            # Store gaps in database
            # (Simplified - in production, parse Claude's response more carefully)
            gap = CoverageGap(
                course_id=course_id,
                gap_description=analysis,
                example_questions=[q.question_text for q in questions[:5]],
                severity="medium"
            )
            db.add(gap)
            db.commit()

            return {
                "gaps": [{"description": analysis, "severity": "medium"}],
                "coverage_score": 0.7,  # Placeholder
                "recommendations": ["Review the analysis and consider uploading additional materials"]
            }

        except Exception as e:
            raise Exception(f"Error in coverage check: {str(e)}")

    def generate_study_pack(self, material_id: int, db: Session) -> Dict[str, Any]:
        """
        Generate summary, key points, and practice questions for a material
        """
        material = db.query(Material).filter(Material.id == material_id).first()
        if not material:
            raise ValueError("Material not found")

        # Get chunks for this material
        chunks = db.query(Material).filter(Material.id == material_id).first().chunks

        # Combine chunk texts
        material_text = "\n\n".join([chunk.chunk_text for chunk in chunks[:10]])  # First 10 chunks

        prompt = prompt_templates.create_summarizer_prompt(material_text, material.material_type)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an educational content summarizer. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.5
            )

            # Parse JSON response
            result = json.loads(response.choices[0].message.content)

            # Update material with study pack
            material.summary = result.get("summary", "")
            material.key_points = result.get("key_points", [])
            material.practice_questions = result.get("practice_questions", [])
            db.commit()

            return result

        except Exception as e:
            raise Exception(f"Error generating study pack: {str(e)}")

    def extract_syllabus_fields(self, syllabus_text: str, course_id: int, db: Session):
        """
        Extract structured fields from syllabus
        """
        prompt = prompt_templates.create_syllabus_extraction_prompt(syllabus_text)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a syllabus parser. Extract structured information and respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )

            # Parse JSON response
            fields = json.loads(response.choices[0].message.content)

            # Update course
            course = db.query(Course).filter(Course.id == course_id).first()
            course.office_hours = fields.get("office_hours")
            course.instructor_email = fields.get("instructor_email")
            course.location = fields.get("location")
            course.late_policy = fields.get("late_policy")
            db.commit()

            return fields

        except Exception as e:
            raise Exception(f"Error extracting syllabus fields: {str(e)}")


# Global instance
claude_service = ClaudeService()
