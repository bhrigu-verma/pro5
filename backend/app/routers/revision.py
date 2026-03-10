"""Spaced repetition router – revision card management."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import RevisionCard, User
from ..schemas import CreateCardRequest, ReviewCardRequest, RevisionCardOut
from ..services.deps import get_current_user
from ..services.spaced_repetition import sm2_update

router = APIRouter(prefix="/revision", tags=["Spaced Repetition"])


@router.get("/due", response_model=list[RevisionCardOut])
def get_due_cards(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 20,
):
    """Get revision cards due for review today."""
    cards = (
        db.query(RevisionCard)
        .filter(
            RevisionCard.user_id == user.id,
            RevisionCard.next_review_on <= date.today(),
        )
        .order_by(RevisionCard.next_review_on)
        .limit(limit)
        .all()
    )
    return [RevisionCardOut.model_validate(c) for c in cards]


@router.post("/cards", response_model=RevisionCardOut)
def create_card(
    payload: CreateCardRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new revision card."""
    card = RevisionCard(
        user_id=user.id,
        card_type=payload.card_type,
        front=payload.front,
        back=payload.back,
        topic=payload.topic,
        next_review_on=date.today(),
        interval_days=1,
        ease_factor=2.5,
        repetitions=0,
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    return RevisionCardOut.model_validate(card)


@router.post("/review")
def review_card(
    payload: ReviewCardRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a review for a revision card (SM-2 algorithm)."""
    card = (
        db.query(RevisionCard)
        .filter(RevisionCard.id == payload.card_id, RevisionCard.user_id == user.id)
        .first()
    )
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    new_reps, new_interval, new_ease, next_date = sm2_update(
        quality=payload.quality,
        repetitions=card.repetitions,
        interval_days=card.interval_days,
        ease_factor=card.ease_factor,
    )

    card.repetitions = new_reps
    card.interval_days = new_interval
    card.ease_factor = new_ease
    card.next_review_on = next_date
    db.commit()

    return {
        "card_id": card.id,
        "next_review_on": next_date.isoformat(),
        "interval_days": new_interval,
        "ease_factor": new_ease,
        "repetitions": new_reps,
    }


@router.get("/stats")
def revision_stats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get revision statistics."""
    total = db.query(RevisionCard).filter(RevisionCard.user_id == user.id).count()
    due_today = (
        db.query(RevisionCard)
        .filter(
            RevisionCard.user_id == user.id,
            RevisionCard.next_review_on <= date.today(),
        )
        .count()
    )
    mature = (
        db.query(RevisionCard)
        .filter(
            RevisionCard.user_id == user.id,
            RevisionCard.interval_days >= 21,
        )
        .count()
    )

    return {
        "total_cards": total,
        "due_today": due_today,
        "mature_cards": mature,
        "new_cards": total - mature,
    }
