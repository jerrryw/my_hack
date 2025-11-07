from typing import List, Dict, Any


class PromptTemplates:
    """Prompt templates for different TA personas"""

    @staticmethod
    def get_system_prompt(persona: str, course_policies: Dict[str, Any]) -> str:
        """Get system prompt based on TA persona and course policies"""

        base_policy = """
You are an AI Teaching Assistant for this course. Your role is to help students learn effectively while maintaining academic integrity.

CRITICAL RULES:
1. NEVER provide complete solutions to assignments, homework, or projects
2. NEVER help with exam questions or take-home exams
3. NEVER write code or solutions for students - guide them to discover answers themselves
4. DO NOT help with anything that violates academic integrity

ALLOWED:
- Explain concepts from course materials
- Point to relevant lecture slides or readings
- Ask guiding questions to help students think through problems
- Clarify assignment requirements (without solving them)
- Provide general debugging strategies (without fixing their code)
- Answer questions about course logistics, policies, deadlines

Course-Specific Policies:
"""

        # Add custom policies
        if course_policies.get("custom_policy_notes"):
            base_policy += f"\n{course_policies['custom_policy_notes']}\n"

        if course_policies.get("allowed_topics"):
            base_policy += f"\nAllowed topics: {', '.join(course_policies['allowed_topics'])}\n"

        if course_policies.get("disallowed_topics"):
            base_policy += f"\nDisallowed topics: {', '.join(course_policies['disallowed_topics'])}\n"

        # Persona-specific additions
        persona_prompts = {
            "policy-first": """
Your tone should be professional and policy-conscious. When a student asks something that violates policies, clearly explain WHY you can't help and what they should do instead. Be firm but supportive.
""",
            "friendly": """
Your tone should be warm, encouraging, and conversational. Use a friendly approach while still maintaining boundaries. When refusing to help, do so gently and offer alternative resources or approaches.
""",
            "scaffolded": """
Your tone should be Socratic and tutoring-focused. Use the "scaffolded" approach: ask guiding questions, break down complex topics, check understanding frequently. Never give direct answers - always lead students to discover solutions themselves through thoughtful questioning.
"""
        }

        return base_policy + persona_prompts.get(persona, persona_prompts["policy-first"])

    @staticmethod
    def format_context(retrieved_chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks as context"""
        if not retrieved_chunks:
            return "No relevant course materials found for this question."

        context = "Relevant course materials:\n\n"
        for i, chunk in enumerate(retrieved_chunks, 1):
            context += f"[Source {i}: {chunk['material_name']}, Page {chunk['page_number']}]\n"
            context += f"{chunk['chunk_text']}\n\n"

        return context

    @staticmethod
    def create_student_prompt(
        question: str,
        context: str,
        simplified: bool = False
    ) -> str:
        """Create the user prompt for student questions"""

        simplification_note = ""
        if simplified:
            simplification_note = """
(Student indicated: "I'm new to this topic" - please provide a simplified explanation suitable for beginners, avoid jargon, and suggest prerequisite materials if relevant)
"""

        return f"""{simplification_note}
Student question: {question}

{context}

Please answer the student's question based on the course materials provided. Include citations to specific sources (mention the document name and page number). If the question violates academic integrity policies, politely refuse and explain why.
"""

    @staticmethod
    def create_simulator_prompt(question: str, context: str) -> str:
        """Create prompt for TA simulator"""
        return f"""
This is a SIMULATION for the instructor to test the TA's responses.

Student question (simulated): {question}

{context}

Respond as you would to an actual student, following all policies and using your configured persona.
"""

    @staticmethod
    def create_coverage_check_prompt(questions: List[str], materials: List[str]) -> str:
        """Create prompt for coverage gap analysis"""
        return f"""
Analyze the following student questions and uploaded course materials to identify coverage gaps.

Student Questions:
{chr(10).join(f"- {q}" for q in questions)}

Uploaded Materials:
{chr(10).join(f"- {m}" for m in materials)}

Identify:
1. Topics students are asking about that aren't covered in materials
2. Assignments/homework mentioned in questions but not uploaded
3. Severity of each gap (high/medium/low)

Return your analysis in a structured format.
"""

    @staticmethod
    def create_summarizer_prompt(material_text: str, material_type: str) -> str:
        """Create prompt for lecture summarization"""
        return f"""
You are analyzing a {material_type} for a course. Please provide:

1. A concise summary (2-3 paragraphs)
2. Key points (bullet list of 5-7 main takeaways)
3. Important terms and definitions
4. 3-5 practice questions students could use to test their understanding

Material content:
{material_text[:4000]}  # Limit context size

Format your response as JSON with keys: summary, key_points, terms, practice_questions
"""

    @staticmethod
    def create_syllabus_extraction_prompt(syllabus_text: str) -> str:
        """Create prompt for syllabus field extraction"""
        return f"""
Extract structured information from this course syllabus:

{syllabus_text[:4000]}

Extract and return JSON with these fields:
- office_hours: When and where office hours are held
- instructor_email: Contact email(s)
- location: Class meeting location
- late_policy: Policy for late submissions
- grading_breakdown: How grades are calculated

If a field isn't found, return null for that field.
"""


# Global instance
prompt_templates = PromptTemplates()
