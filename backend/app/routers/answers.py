"""Answer evaluation router – typed and handwritten answer assessment."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AnswerEvaluation, User
from ..schemas import EvaluateAnswerRequest, EvaluationResponse, EvaluationScores
from ..services.deps import get_current_user
from ..services.evaluator import evaluate_answer_heuristic
from ..services.llm import evaluate_answer as llm_evaluate

router = APIRouter(prefix="/answers", tags=["Answer Evaluation"])


@router.post("/evaluate", response_model=EvaluationResponse)
def evaluate_answer(
    payload: EvaluateAnswerRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Evaluate a UPSC Mains answer.

    Scores on 6 dimensions (each 0-10):
    - **Relevance**: Does the answer match the question demand?
    - **Structure**: Intro → Body → Conclusion flow
    - **Content Depth**: Conceptual accuracy and depth
    - **Examples**: Indian examples, data, constitutional references
    - **Language**: Formal, precise exam-suitable language
    - **Word Limit**: Adherence to asked word count
    """
    if len(payload.answer_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Answer too short for evaluation")

    # Try LLM evaluation first, fall back to heuristic
    from ..config import settings
    if settings.openai_api_key:
        result = llm_evaluate(
            question=payload.question_text,
            answer=payload.answer_text,
            topic=payload.topic,
            word_limit=payload.word_limit,
        )
    else:
        result = evaluate_answer_heuristic(
            question=payload.question_text,
            answer=payload.answer_text,
            word_limit=payload.word_limit,
        )

    scores = result.get("scores", {})

    # Save evaluation
    evaluation = AnswerEvaluation(
        user_id=user.id,
        question_text=payload.question_text,
        topic=payload.topic,
        paper=payload.paper,
        answer_text=payload.answer_text,
        is_handwritten=payload.is_handwritten,
        score_relevance=scores.get("relevance", 0),
        score_structure=scores.get("structure", 0),
        score_content_depth=scores.get("content_depth", 0),
        score_examples=scores.get("examples", 0),
        score_language=scores.get("language", 0),
        score_word_limit=scores.get("word_limit", 0),
        total_score=scores.get("total", 0),
        feedback=result.get("feedback", ""),
        model_answer=result.get("model_answer", ""),
        word_count=result.get("word_count", 0),
    )
    db.add(evaluation)
    db.commit()

    return EvaluationResponse(
        scores=EvaluationScores(**scores),
        word_count=result.get("word_count", 0),
        feedback=result.get("feedback", ""),
        strengths=result.get("strengths", []),
        improvements=result.get("improvements", []),
        model_answer=result.get("model_answer", ""),
    )


@router.get("/history")
def get_evaluation_history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 20,
):
    """Get past answer evaluations for the current user."""
    evals = (
        db.query(AnswerEvaluation)
        .filter(AnswerEvaluation.user_id == user.id)
        .order_by(AnswerEvaluation.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": e.id,
            "topic": e.topic,
            "paper": e.paper,
            "total_score": e.total_score,
            "word_count": e.word_count,
            "feedback": e.feedback[:200],
            "created_at": e.created_at,
        }
        for e in evals
    ]
