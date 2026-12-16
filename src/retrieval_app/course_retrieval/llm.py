
import json

import ollama

from retrieval_app.course_retrieval.schemas import CourseIntent


class LocalLLMError(RuntimeError):
    """Raised when the local Ollama model cannot be reached or fails."""

    pass


class CourseLLM:
    """Local Qwen interface for course understanding."""

    def __init__(
        self,
        host: str,
        model: str,
    ) -> None:
        self.client = ollama.Client(host=host)
        self.model = model

    def identify_course(
        self,
        query: str,
        catalog: list[dict],
    ) -> CourseIntent:
        """Identify the requested intent and course from the database catalog."""

        catalog_json = json.dumps(
            catalog,
            ensure_ascii=False,
        )

        messages = [
            {
                "role": "system",
                "content": """
You are an academic course identification assistant.

Your task is to understand the student's question and identify
the exact course from the supplied course catalog.

Rules:
1. Only use course codes that exist in the supplied catalog.
2. Never invent or modify a course code.
3. If the student asks about prerequisites, use
   "get_prerequisites" as the intent.
4. For unrelated questions, use "other".
5. If the course cannot be identified confidently, return null
   for course_code and provide a clarification question.
6. If multiple courses could match the question, do not guess.
7. Return only the structured output matching the required schema.
""",
            },
            {
                "role": "user",
                "content": f"""
Course catalog:

{catalog_json}

Student question:

{query}
""",
            },
        ]

        # Call the local Qwen model.
        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                format=CourseIntent.model_json_schema(),
                options={
                    "temperature": 0,
                },
            )

        except Exception as exc:
            raise LocalLLMError(
                "Could not communicate with the local Qwen model "
                "while identifying the course."
            ) from exc

        # Validate the model's structured response.
        try:
            return CourseIntent.model_validate_json(
                response.message.content
            )

        except Exception as exc:
            raise LocalLLMError(
                "Qwen returned an invalid course identification response."
            ) from exc
