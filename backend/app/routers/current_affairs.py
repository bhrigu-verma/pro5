"""Current affairs router – daily brief and archive."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import CurrentAffairItem, User
from ..schemas import DailyBriefResponse, MCQOption, MCQQuestion
from ..services.current_affairs import get_daily_brief
from ..services.deps import get_current_user

router = APIRouter(prefix="/current-affairs", tags=["Current Affairs"])


@router.get("/daily", response_model=DailyBriefResponse)
def daily_brief(user: User = Depends(get_current_user)):
    """
    Get today's 15-minute current affairs brief.

    Includes:
    - Summarized news items from The Hindu, PIB, PRS
    - Each item linked to relevant UPSC syllabus topics
    - 10 MCQs generated from today's news
    """
    raw = get_daily_brief()

    # Convert raw items to proper schema
    items = []
    for item in raw["items"]:
        items.append({
            "id": item.get("id", 0),
            "source": item["source"],
            "title": item["title"],
            "summary": item["summary"],
            "detailed_analysis": item.get("detailed_analysis", ""),
            "syllabus_links": item.get("syllabus_links", []),
            "tags": item.get("tags", []),
            "published_on": raw["date"],
        })

    mcqs = []
    for q in raw["mcqs"]:
        opts = q.get("options", [])
        if isinstance(opts, list):
            options = [MCQOption(key=o.get("key", ""), text=o.get("text", "")) for o in opts]
        elif isinstance(opts, dict):
            options = [MCQOption(key=k, text=v) for k, v in opts.items()]
        else:
            options = []

        mcqs.append(MCQQuestion(
            question=q.get("question", ""),
            options=options,
            correct_key=q.get("correct_key", "A"),
            explanation=q.get("explanation", ""),
            difficulty=q.get("difficulty", "medium"),
            topic=q.get("topic", "Current Affairs"),
        ))

    return DailyBriefResponse(
        date=raw["date"],
        items=items,
        mcqs=mcqs,
        reading_time_minutes=raw.get("reading_time_minutes", 15),
    )


@router.get("/archive")
def get_archive(
    start_date: date = Query(default=None),
    end_date: date = Query(default=None),
    source: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get archived current affairs items."""
    query = db.query(CurrentAffairItem).order_by(CurrentAffairItem.published_on.desc())

    if start_date:
        query = query.filter(CurrentAffairItem.published_on >= start_date)
    if end_date:
        query = query.filter(CurrentAffairItem.published_on <= end_date)
    if source:
        query = query.filter(CurrentAffairItem.source == source)

    items = query.limit(50).all()
    return [
        {
            "id": item.id,
            "source": item.source,
            "title": item.title,
            "summary": item.summary,
            "syllabus_links": item.syllabus_links or [],
            "tags": item.tags or [],
            "published_on": item.published_on,
        }
        for item in items
    ]
