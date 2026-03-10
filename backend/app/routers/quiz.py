"""Quiz router – generate quizzes, submit answers, track performance."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import QuizAttempt, User
from ..schemas import (
    MCQOption,
    MCQQuestion,
    QuizGenerateRequest,
    QuizResult,
    QuizSubmitRequest,
)
from ..services.deps import get_current_user
from ..services.llm import generate_mcqs
from ..services.mcq import get_questions_from_bank, get_sample_pyqs

router = APIRouter(prefix="/quiz", tags=["Quiz Engine"])


@router.post("/generate", response_model=list[MCQQuestion])
def generate_quiz(
    payload: QuizGenerateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a quiz with MCQs for a given topic."""
    questions = []

    # Try question bank first
    bank_questions = get_questions_from_bank(
        db, payload.topic, payload.difficulty, payload.num_questions, payload.include_pyq
    )

    if bank_questions:
        for q in bank_questions:
            options = [
                MCQOption(key=k, text=v)
                for k, v in (q.get("options") or {}).items()
            ]
            questions.append(MCQQuestion(
                id=q.get("id"),
                question=q["question"],
                options=options,
                correct_key=q["correct_key"],
                explanation=q["explanation"],
                difficulty=q["difficulty"],
                topic=q["topic"],
                is_pyq=q.get("is_pyq", False),
                pyq_year=q.get("pyq_year"),
            ))

    # If not enough from bank, add PYQs
    if payload.include_pyq and len(questions) < payload.num_questions:
        pyqs = get_sample_pyqs(payload.topic, payload.num_questions - len(questions))
        for q in pyqs:
            options = [MCQOption(key=k, text=v) for k, v in q["options"].items()]
            questions.append(MCQQuestion(
                question=q["question"],
                options=options,
                correct_key=q["correct_key"],
                explanation=q["explanation"],
                difficulty=q["difficulty"],
                topic=q["topic"],
                is_pyq=True,
                pyq_year=q.get("year"),
            ))

    # Fill remaining with AI-generated questions
    remaining = payload.num_questions - len(questions)
    if remaining > 0:
        ai_questions = generate_mcqs(payload.topic, payload.difficulty, remaining, payload.paper)
        for q in ai_questions:
            opts = q.get("options", {})
            if isinstance(opts, dict):
                options = [MCQOption(key=k, text=v) for k, v in opts.items()]
            else:
                options = [MCQOption(key=chr(65 + i), text=str(o)) for i, o in enumerate(opts)]

            questions.append(MCQQuestion(
                question=q.get("question", ""),
                options=options,
                correct_key=q.get("correct_key", "A"),
                explanation=q.get("explanation", ""),
                difficulty=payload.difficulty,
                topic=payload.topic,
            ))

    return questions[:payload.num_questions]


@router.post("/submit", response_model=QuizResult)
def submit_quiz(
    payload: QuizSubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit quiz answers and get results with analytics."""
    total = len(payload.answers)
    correct = sum(1 for a in payload.answers if a.get("selected") == a.get("correct"))
    score = round((correct / max(total, 1)) * 100, 1)

    # Identify weak concepts
    wrong_answers = [a for a in payload.answers if a.get("selected") != a.get("correct")]
    weak_concepts = list(set(a.get("concept", payload.topic) for a in wrong_answers))

    # Save attempt
    attempt = QuizAttempt(
        user_id=user.id,
        topic=payload.topic,
        paper=payload.paper,
        score=score,
        total_questions=total,
        correct_count=correct,
        difficulty=payload.difficulty,
        time_taken_seconds=payload.time_taken_seconds,
        answers_detail={"answers": payload.answers},
    )
    db.add(attempt)
    db.commit()

    return QuizResult(
        score=score,
        total=total,
        correct=correct,
        accuracy_pct=round(correct / max(total, 1) * 100, 1),
        topic=payload.topic,
        weak_concepts=weak_concepts[:5],
    )
