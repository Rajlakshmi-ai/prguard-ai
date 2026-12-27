from typing import List, Literal
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from app.config import settings


class ReviewComment(BaseModel):
    path: str = Field(description="Relative file path in the repository")
    line: int = Field(description="Line number in the new version of the file")
    severity: Literal["critical", "warning", "suggestion"]
    category: Literal["security", "bug", "performance", "style"]
    comment: str = Field(description="Concise explanation of the issue")
    suggested_fix: str = Field(description="Replacement code snippet if applicable, else empty string")


class PRReviewResult(BaseModel):
    summary: str = Field(description="High-level 2-sentence review summary")
    comments: List[ReviewComment] = Field(default_factory=list)


def analyze_diff(diff_text: str) -> PRReviewResult:
    """Sends a unified git diff to Gemini and returns a structured PR review."""
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is missing in backend/.env")

    client = genai.Client(api_key=settings.gemini_api_key)

    prompt = (
        "You are PRGuard AI, a senior software engineer reviewing a GitHub Pull Request diff. "
        "Identify real bugs, security vulnerabilities, performance issues, or meaningful code quality improvements. "
        "Only comment on added or modified lines shown in the diff. "
        "Be concise, actionable, and accurate with file paths and line numbers.\n\n"
        f"DIFF:\n{diff_text}"
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=PRReviewResult,
            temperature=0.2,
        ),
    )

    return PRReviewResult.model_validate_json(response.text)
