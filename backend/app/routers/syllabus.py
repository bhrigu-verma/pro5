"""Syllabus router – browse UPSC syllabus tree."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import SyllabusTopic
from ..schemas import SyllabusTopicOut

router = APIRouter(prefix="/syllabus", tags=["Syllabus"])


@router.get("/tree")
def get_syllabus_tree(
    exam_track: str = Query(default="UPSC_CSE"),
    db: Session = Depends(get_db),
) -> dict:
    """Get the full syllabus tree grouped by stage → paper → topics."""
    rows = (
        db.query(SyllabusTopic)
        .filter(SyllabusTopic.exam_track == exam_track)
        .order_by(SyllabusTopic.stage, SyllabusTopic.paper, SyllabusTopic.id)
        .all()
    )

    tree: dict = {}
    for row in rows:
        stage = tree.setdefault(row.stage, {})
        paper = stage.setdefault(row.paper, [])
        paper.append({
            "id": row.id,
            "topic": row.topic,
            "subtopic": row.subtopic,
            "weightage": row.weightage,
            "recommended_hours": row.recommended_hours,
            "source_url": row.source_url,
        })

    return tree


@router.get("/topics", response_model=list[SyllabusTopicOut])
def list_topics(
    exam_track: str = Query(default="UPSC_CSE"),
    stage: str | None = None,
    paper: str | None = None,
    db: Session = Depends(get_db),
):
    """List syllabus topics with optional filters."""
    query = db.query(SyllabusTopic).filter(SyllabusTopic.exam_track == exam_track)
    if stage:
        query = query.filter(SyllabusTopic.stage == stage)
    if paper:
        query = query.filter(SyllabusTopic.paper == paper)
    return query.order_by(SyllabusTopic.id).all()


@router.get("/search")
def search_topics(
    q: str = Query(min_length=2),
    exam_track: str = Query(default="UPSC_CSE"),
    db: Session = Depends(get_db),
):
    """Search syllabus topics by keyword."""
    pattern = f"%{q}%"
    rows = (
        db.query(SyllabusTopic)
        .filter(
            SyllabusTopic.exam_track == exam_track,
            (SyllabusTopic.topic.ilike(pattern)) | (SyllabusTopic.subtopic.ilike(pattern)),
        )
        .limit(20)
        .all()
    )
    return [
        {
            "id": r.id,
            "stage": r.stage,
            "paper": r.paper,
            "topic": r.topic,
            "subtopic": r.subtopic,
        }
        for r in rows
    ]
