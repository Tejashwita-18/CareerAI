"""
The exact shape of the feedback we ask Gemini for.

Asking for structured JSON (instead of free text) means the reply always has
the same parts, so the app can show it neatly instead of dumping raw text.
"""

from pydantic import BaseModel, Field


class BulletRewrite(BaseModel):
    original: str = Field(description="A bullet copied exactly from the resume.")
    improved: str = Field(description="A stronger version targeted at this job.")


class LearningStep(BaseModel):
    skill: str = Field(description="A missing skill worth learning.")
    why: str = Field(description="Why it matters for this job, in one sentence.")
    how: str = Field(description="A concrete way to learn or show it, in one sentence.")


class CareerFeedbackSchema(BaseModel):
    summary: str = Field(description="2-3 sentences on fit and the single most important fix.")
    strengths: list[str] = Field(description="3-5 strengths relevant to this job.")
    gaps: list[str] = Field(description="3-5 gaps or weaknesses for this job.")
    bullet_rewrites: list[BulletRewrite] = Field(description="2-3 resume bullets rewritten for this job.")
    keywords_to_add: list[str] = Field(description="Up to 8 important job keywords missing from the resume.")
    learning_plan: list[LearningStep] = Field(description="Up to 4 skills to learn, most important first.")
    next_steps: list[str] = Field(description="3 short, practical actions for this application.")
