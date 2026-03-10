"""Analytics router – performance tracking and readiness assessment."""

from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AnswerEvaluation, DailyTask, QuizAttempt, RevisionCard, StudyPlan, User
from ..schemas import AnalyticsSummary, TopicScore
from ..services.deps import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def get_summary(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Comprehensive performance analytics including:
    - Overall readiness score
    - Weak and strong topics
    - Study streak and hours
    - Cards due for revision
    """
    # Quiz performance by topic
    quiz_rows = (
        db.query(
            QuizAttempt.topic,
            QuizAttempt.paper,
            func.avg(QuizAttempt.score).label("avg_score"),
            func.count(QuizAttempt.id).label("attempts"),
        )
        .filter(QuizAttempt.user_id == user.id)
        .group_by(QuizAttempt.topic, QuizAttempt.paper)
        .all()
    )

    topic_scores = [
        TopicScore(topic=r.topic, paper=r.paper, avg_score=round(r.avg_score, 1), attempts=r.attempts)
        for r in quiz_rows
    ]

    # Sort for weak/strong
    sorted_topics = sorted(topic_scores, key=lambda t: t.avg_score)
    weak = sorted_topics[:5]
    strong = sorted_topics[-5:][::-1] if len(sorted_topics) >= 5 else sorted_topics[::-1]

    # Readiness score
    total_quizzes = db.query(QuizAttempt).filter(QuizAttempt.user_id == user.id).count()
    if topic_scores:
        avg_all = sum(t.avg_score for t in topic_scores) / len(topic_scores)
        readiness_score = round(avg_all, 1)
    else:
        readiness_score = 0.0

    readiness = "low" if readiness_score < 45 else "moderate" if readiness_score < 70 else "high"

    # Answer evaluations count
    total_evals = db.query(AnswerEvaluation).filter(AnswerEvaluation.user_id == user.id).count()

    # Cards due today
    cards_due = (
        db.query(RevisionCard)
        .filter(RevisionCard.user_id == user.id, RevisionCard.next_review_on <= date.today())
        .count()
    )

    # Study streak (consecutive days with completed tasks)
    streak = 0
    check_date = date.today()
    for _ in range(365):
        completed = (
            db.query(DailyTask)
            .join(StudyPlan)
            .filter(
                StudyPlan.user_id == user.id,
                DailyTask.task_date == check_date,
                DailyTask.is_completed.is_(True),
            )
            .count()
        )
        if completed > 0:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    # Study hours this week
    week_start = date.today() - timedelta(days=date.today().weekday())
    hours_row = (
        db.query(func.sum(DailyTask.hours_allocated))
        .join(StudyPlan)
        .filter(
            StudyPlan.user_id == user.id,
            DailyTask.task_date >= week_start,
            DailyTask.is_completed.is_(True),
        )
        .scalar()
    )

    return AnalyticsSummary(
        user_id=user.id,
        readiness=readiness,
        readiness_score=readiness_score,
        total_quizzes=total_quizzes,
        total_answers_evaluated=total_evals,
        cards_due_today=cards_due,
        weak_topics=weak,
        strong_topics=strong,
        daily_streak=streak,
        study_hours_this_week=round(hours_row or 0, 1),
    )


@router.get("/topic-progress")
def topic_progress(
    paper: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get detailed progress per topic."""
    query = (
        db.query(
            QuizAttempt.topic,
            QuizAttempt.paper,
            func.avg(QuizAttempt.score).label("avg_score"),
            func.count(QuizAttempt.id).label("attempts"),
            func.max(QuizAttempt.score).label("best_score"),
            func.min(QuizAttempt.score).label("worst_score"),
        )
        .filter(QuizAttempt.user_id == user.id)
    )
    if paper:
        query = query.filter(QuizAttempt.paper == paper)

    rows = query.group_by(QuizAttempt.topic, QuizAttempt.paper).all()

    return [
        {
            "topic": r.topic,
            "paper": r.paper,
            "avg_score": round(r.avg_score, 1),
            "best_score": round(r.best_score, 1),
            "worst_score": round(r.worst_score, 1),
            "attempts": r.attempts,
            "trend": "improving" if r.attempts > 2 else "insufficient-data",
        }
        for r in rows
    ]


@router.get("/answer-trends")
def answer_trends(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get answer evaluation score trends over time."""
    evals = (
        db.query(AnswerEvaluation)
        .filter(AnswerEvaluation.user_id == user.id)
        .order_by(AnswerEvaluation.created_at.desc())
        .limit(50)
        .all()
    )

    return [
        {
            "date": e.created_at.date().isoformat(),
            "topic": e.topic,
            "total_score": e.total_score,
            "relevance": e.score_relevance,
            "structure": e.score_structure,
            "examples": e.score_examples,
        }
        for e in evals
    ]
