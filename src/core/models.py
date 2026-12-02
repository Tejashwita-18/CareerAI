"""
Simple data containers passed between the parts of the app.
"""

from dataclasses import dataclass, field


class InputError(Exception):
    """A problem with the user's input, with a message that's safe to show them."""


@dataclass
class DocumentText:
    """Text pulled out of a file or web page, plus any links found in it."""

    text: str
    links: list = field(default_factory=list)
    source: str = ""          # e.g. "resume.pdf" or a URL

    @property
    def word_count(self):
        return len(self.text.split())


@dataclass
class SkillMatch:
    """How the resume's skills compare with the job's skills."""

    score: int                      # 0-100, or 0 when the job lists no known skills
    required_matched: list
    required_missing: list
    preferred_matched: list
    preferred_missing: list
    extra_skills: list              # in the resume but not asked for
    skill_categories: dict          # skill name -> category name
    implied_by: dict = field(default_factory=dict)   # e.g. {"SQL": "MySQL"}
    covered_by: dict = field(default_factory=dict)   # e.g. {"Power BI": "Tableau"} for "Power BI or Tableau"

    @property
    def required_total(self):
        return len(self.required_matched) + len(self.required_missing)

    @property
    def preferred_total(self):
        return len(self.preferred_matched) + len(self.preferred_missing)

    @property
    def job_skill_count(self):
        return self.required_total + self.preferred_total

    @property
    def all_matched(self):
        return self.required_matched + self.preferred_matched

    @property
    def all_missing(self):
        return self.required_missing + self.preferred_missing


@dataclass
class ATSCheck:
    """One line of the ATS checklist."""

    key: str
    label: str
    status: str          # "pass", "warn" or "fail"
    points: int
    max_points: int
    detail: str          # what we found
    tip: str = ""        # how to fix it (empty when it passed)


@dataclass
class ATSResult:
    score: int
    checks: list


@dataclass
class AIFeedback:
    """Career feedback, either from Gemini or the built-in fallback."""

    summary: str
    strengths: list
    gaps: list
    bullet_rewrites: list       # list of {"original": ..., "improved": ...}
    keywords_to_add: list
    learning_plan: list         # list of {"skill": ..., "why": ..., "how": ...}
    next_steps: list
    source: str = "offline"     # "gemini" or "offline"
    model: str = ""
    notice: str = ""            # why we fell back, if we did
    notice_level: str = "info"  # "info" (no key set) or "warning" (Gemini failed)


@dataclass
class AnalysisResult:
    match: SkillMatch
    ats: ATSResult
    resume_word_count: int
    jd_word_count: int
    jd_source: str = ""
    feedback: AIFeedback = None
    jd_text: str = ""            # kept so the job ad can be shown with skills highlighted
