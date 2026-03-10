"""SQLAlchemy ORM models for ParikshaMitra."""

from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


# ── Users ─────────────────────────────────────────────────────────────────────


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(190), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(256))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)

    # Onboarding profile
    preferred_language: Mapped[str] = mapped_column(String(20), default="english")
    exam_track: Mapped[str] = mapped_column(String(50), default="UPSC_CSE")
    target_exam_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    daily_hours: Mapped[float] = mapped_column(Float, default=4.0)
    level: Mapped[str] = mapped_column(String(20), default="beginner")
    weak_areas: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=dict)
    optional_subject: Mapped[str | None] = mapped_column(String(100), nullable=True)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    plans: Mapped[list["StudyPlan"]] = relationship(back_populates="user", cascade="all, delete")
    quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="user", cascade="all, delete")
    revision_cards: Mapped[list["RevisionCard"]] = relationship(back_populates="user", cascade="all, delete")
    evaluations: Mapped[list["AnswerEvaluation"]] = relationship(back_populates="user", cascade="all, delete")


# ── Syllabus ──────────────────────────────────────────────────────────────────


class SyllabusTopic(Base):
    __tablename__ = "syllabus_topics"
    __table_args__ = (
        Index("ix_syllabus_track_stage_paper", "exam_track", "stage", "paper"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exam_track: Mapped[str] = mapped_column(String(50), index=True)
    stage: Mapped[str] = mapped_column(String(30), index=True)   # Prelims | Mains
    paper: Mapped[str] = mapped_column(String(60), index=True)   # GS1, GS2-CSAT, Essay, Optional …
    topic: Mapped[str] = mapped_column(String(255), index=True)
    subtopic: Mapped[str] = mapped_column(String(500))
    weightage: Mapped[int] = mapped_column(Integer, default=5)    # 1-10 relative importance
    recommended_hours: Mapped[float] = mapped_column(Float, default=6.0)
    source_url: Mapped[str] = mapped_column(String(500))
    source_note: Mapped[str] = mapped_column(Text)

    # Questions linked to this topic
    questions: Mapped[list["Question"]] = relationship(back_populates="syllabus_topic", cascade="all, delete")


# ── Question Bank ─────────────────────────────────────────────────────────────


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    syllabus_topic_id: Mapped[int | None] = mapped_column(ForeignKey("syllabus_topics.id"), nullable=True)
    exam_track: Mapped[str] = mapped_column(String(50), index=True, default="UPSC_CSE")
    question_type: Mapped[str] = mapped_column(String(20), default="mcq")  # mcq | subjective
    difficulty: Mapped[str] = mapped_column(String(20), default="medium")  # easy | medium | hard
    question_text: Mapped[str] = mapped_column(Text)
    options: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # {"A": "…", "B": "…", …}
    correct_answer: Mapped[str] = mapped_column(String(500))
    explanation: Mapped[str] = mapped_column(Text)
    tags: Mapped[list | None] = mapped_column(JSON, nullable=True)   # ["polity", "article-356"]
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)  # PYQ year if applicable
    is_pyq: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    syllabus_topic: Mapped[SyllabusTopic | None] = relationship(back_populates="questions")


# ── Study Plans ───────────────────────────────────────────────────────────────


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(255), default="My Study Plan")
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    phase: Mapped[str] = mapped_column(String(30), default="foundation")
    plan_data: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="plans")
    daily_tasks: Mapped[list["DailyTask"]] = relationship(back_populates="plan", cascade="all, delete")


class DailyTask(Base):
    __tablename__ = "daily_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("study_plans.id"), index=True)
    task_date: Mapped[date] = mapped_column(Date, index=True)
    paper: Mapped[str] = mapped_column(String(60))
    topic: Mapped[str] = mapped_column(String(255))
    subtopic: Mapped[str] = mapped_column(String(500))
    hours_allocated: Mapped[float] = mapped_column(Float)
    task_description: Mapped[str] = mapped_column(Text)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    plan: Mapped[StudyPlan] = relationship(back_populates="daily_tasks")


# ── Quiz ──────────────────────────────────────────────────────────────────────


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    __table_args__ = (
        Index("ix_quiz_user_topic", "user_id", "topic"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    topic: Mapped[str] = mapped_column(String(255), index=True)
    paper: Mapped[str] = mapped_column(String(60), default="GS1")
    score: Mapped[float] = mapped_column(Float)
    total_questions: Mapped[int] = mapped_column(Integer)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    difficulty: Mapped[str] = mapped_column(String(20), default="medium")
    time_taken_seconds: Mapped[int] = mapped_column(Integer, default=0)
    answers_detail: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="quiz_attempts")


# ── Spaced Repetition ────────────────────────────────────────────────────────


class RevisionCard(Base):
    __tablename__ = "revision_cards"
    __table_args__ = (
        Index("ix_revision_user_next", "user_id", "next_review_on"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    card_type: Mapped[str] = mapped_column(String(40), default="concept")  # concept | current_affair | pyq
    front: Mapped[str] = mapped_column(Text)  # Question / prompt
    back: Mapped[str] = mapped_column(Text)   # Answer / explanation
    topic: Mapped[str] = mapped_column(String(255), index=True)
    next_review_on: Mapped[date] = mapped_column(Date)
    interval_days: Mapped[int] = mapped_column(Integer, default=1)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="revision_cards")


# ── Current Affairs ───────────────────────────────────────────────────────────


class CurrentAffairItem(Base):
    __tablename__ = "current_affair_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(100), index=True)
    url: Mapped[str] = mapped_column(String(500), default="")
    title: Mapped[str] = mapped_column(String(300))
    summary: Mapped[str] = mapped_column(Text)
    detailed_analysis: Mapped[str] = mapped_column(Text, default="")
    syllabus_links: Mapped[list | None] = mapped_column(JSON, nullable=True)
    tags: Mapped[list | None] = mapped_column(JSON, nullable=True)
    published_on: Mapped[date] = mapped_column(Date, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ── Answer Evaluation ────────────────────────────────────────────────────────


class AnswerEvaluation(Base):
    __tablename__ = "answer_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    question_text: Mapped[str] = mapped_column(Text, default="")
    topic: Mapped[str] = mapped_column(String(255))
    paper: Mapped[str] = mapped_column(String(60), default="GS1")
    answer_text: Mapped[str] = mapped_column(Text)
    is_handwritten: Mapped[bool] = mapped_column(Boolean, default=False)
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Scoring (each out of 10)
    score_relevance: Mapped[float] = mapped_column(Float, default=0)
    score_structure: Mapped[float] = mapped_column(Float, default=0)
    score_content_depth: Mapped[float] = mapped_column(Float, default=0)
    score_examples: Mapped[float] = mapped_column(Float, default=0)
    score_language: Mapped[float] = mapped_column(Float, default=0)
    score_word_limit: Mapped[float] = mapped_column(Float, default=0)
    total_score: Mapped[float] = mapped_column(Float, default=0)

    feedback: Mapped[str] = mapped_column(Text, default="")
    model_answer: Mapped[str] = mapped_column(Text, default="")
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="evaluations")
