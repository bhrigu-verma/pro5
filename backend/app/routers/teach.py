"""Teaching engine router – AI-powered topic explanations."""

from fastapi import APIRouter, Depends

from ..models import User
from ..schemas import ExplainRequest, ExplainResponse
from ..services.deps import get_current_user
from ..services.llm import explain_topic

router = APIRouter(prefix="/teach", tags=["Teaching Engine"])


@router.post("/explain", response_model=ExplainResponse)
def explain(
    payload: ExplainRequest,
    user: User = Depends(get_current_user),
):
    """
    Get an AI-powered explanation of any UPSC topic.

    Levels:
    - **beginner**: Simple explanation for first-time aspirants
    - **intermediate**: Concept linkages and prelims/mains differentiation
    - **exam-ready**: Answer-writing ready points with examples and pitfalls

    Languages: english | hindi | hinglish
    """
    # Override with user's preferred language if not specified
    lang = payload.language or user.preferred_language

    result = explain_topic(
        topic=payload.topic,
        level=payload.level,
        language=lang,
        follow_up=payload.follow_up,
    )

    return ExplainResponse(
        topic=payload.topic,
        level=payload.level,
        language=lang,
        explanation=result.get("explanation", f"Explanation of {payload.topic}"),
        key_points=result.get("key_points", []),
        examples=result.get("examples", []),
        exam_tips=result.get("exam_tips", []),
        follow_up_supported=True,
    )
