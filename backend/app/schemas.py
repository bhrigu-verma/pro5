"""Pydantic schemas for request/response validation."""

from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


# ── Auth ──────────────────────────────────────────────────────────────────────


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=190)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


# ── User / Onboarding ────────────────────────────────────────────────────────


class OnboardingRequest(BaseModel):
    preferred_language: str = "english"
    exam_track: str = "UPSC_CSE"
    target_exam_date: date
    daily_hours: float = Field(ge=1, le=16, default=4.0)
    level: str = "beginner"
    weak_areas: dict[str, float] = {}
    optional_subject: str | None = None


class UserProfile(BaseModel):
    id: int
    full_name: str
    email: str
    preferred_language: str
    exam_track: str
    target_exam_date: date | None
    daily_hours: float
    level: str
    is_premium: bool
    onboarding_complete: bool
    optional_subject: str | None

    class Config:
        from_attributes = True


# ── Syllabus ──────────────────────────────────────────────────────────────────


class SyllabusTopicOut(BaseModel):
    id: int
    stage: str
    paper: str
    topic: str
    subtopic: str
    weightage: int
    recommended_hours: float

    class Config:
        from_attributes = True


# ── Study Plan ────────────────────────────────────────────────────────────────


class GeneratePlanRequest(BaseModel):
    start_date: date = Field(default_factory=date.today)


class DailyTaskOut(BaseModel):
    id: int
    task_date: date
    paper: str
    topic: str
    subtopic: str
    hours_allocated: float
    task_description: str
    is_completed: bool

    class Config:
        from_attributes = True


class StudyPlanOut(BaseModel):
    id: int
    title: str
    start_date: date
    end_date: date
    phase: str
    is_active: bool
    total_days: int
    tasks_preview: list[DailyTaskOut]

    class Config:
        from_attributes = True


# ── Teaching Engine ───────────────────────────────────────────────────────────


class ExplainRequest(BaseModel):
    topic: str
    level: str = "beginner"  # beginner | intermediate | exam-ready
    language: str = "english"  # english | hindi | hinglish
    follow_up: str | None = None


class ExplainResponse(BaseModel):
    topic: str
    level: str
    language: str
    explanation: str
    key_points: list[str]
    examples: list[str]
    exam_tips: list[str]
    follow_up_supported: bool = True


# ── Quiz ──────────────────────────────────────────────────────────────────────


class QuizGenerateRequest(BaseModel):
    topic: str
    paper: str = "GS1"
    difficulty: str = "medium"
    num_questions: int = Field(default=5, ge=1, le=25)
    include_pyq: bool = False


class MCQOption(BaseModel):
    key: str
    text: str


class MCQQuestion(BaseModel):
    id: int | None = None
    question: str
    options: list[MCQOption]
    correct_key: str
    explanation: str
    difficulty: str
    topic: str
    is_pyq: bool = False
    pyq_year: int | None = None


class QuizSubmitRequest(BaseModel):
    topic: str
    paper: str = "GS1"
    difficulty: str = "medium"
    answers: list[dict]  # [{"question_id": 1, "selected": "B", "correct": "A"}, …]
    time_taken_seconds: int = 0


class QuizResult(BaseModel):
    score: float
    total: int
    correct: int
    accuracy_pct: float
    topic: str
    weak_concepts: list[str]


# ── Current Affairs ───────────────────────────────────────────────────────────


class CurrentAffairOut(BaseModel):
    id: int = 0
    source: str
    title: str
    summary: str
    detailed_analysis: str = ""
    syllabus_links: list[str] = []
    tags: list[str] = []
    published_on: date | None = None

    class Config:
        from_attributes = True


class DailyBriefResponse(BaseModel):
    date: date
    items: list[CurrentAffairOut]
    mcqs: list[MCQQuestion]
    reading_time_minutes: int


# ── Answer Evaluation ────────────────────────────────────────────────────────


class EvaluateAnswerRequest(BaseModel):
    question_text: str
    topic: str
    paper: str = "GS1"
    answer_text: str
    word_limit: int = 150
    is_handwritten: bool = False


class EvaluationScores(BaseModel):
    relevance: float = Field(ge=0, le=10)
    structure: float = Field(ge=0, le=10)
    content_depth: float = Field(ge=0, le=10)
    examples: float = Field(ge=0, le=10)
    language: float = Field(ge=0, le=10)
    word_limit: float = Field(ge=0, le=10)
    total: float = Field(ge=0, le=10)


class EvaluationResponse(BaseModel):
    scores: EvaluationScores
    word_count: int
    feedback: str
    strengths: list[str]
    improvements: list[str]
    model_answer: str


# ── Spaced Repetition ────────────────────────────────────────────────────────


class CreateCardRequest(BaseModel):
    front: str
    back: str
    topic: str
    card_type: str = "concept"


class ReviewCardRequest(BaseModel):
    card_id: int
    quality: int = Field(ge=0, le=5)  # 0=forgot, 5=perfect


class RevisionCardOut(BaseModel):
    id: int
    card_type: str
    front: str
    back: str
    topic: str
    next_review_on: date
    interval_days: int
    repetitions: int

    class Config:
        from_attributes = True


# ── Analytics ─────────────────────────────────────────────────────────────────


class TopicScore(BaseModel):
    topic: str
    paper: str
    avg_score: float
    attempts: int


class AnalyticsSummary(BaseModel):
    user_id: int
    readiness: str  # low | moderate | high
    readiness_score: float
    total_quizzes: int
    total_answers_evaluated: int
    cards_due_today: int
    weak_topics: list[TopicScore]
    strong_topics: list[TopicScore]
    daily_streak: int
    study_hours_this_week: float
