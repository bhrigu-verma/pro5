"""Study plan router – generate and manage personalised study plans."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import DailyTask, StudyPlan, SyllabusTopic, User
from ..schemas import DailyTaskOut, GeneratePlanRequest, StudyPlanOut
from ..services.deps import get_current_user
from ..services.planner import generate_study_plan

router = APIRouter(prefix="/plans", tags=["Study Plans"])


@router.post("/generate", response_model=StudyPlanOut)
def create_plan(
    payload: GeneratePlanRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not user.target_exam_date:
        raise HTTPException(status_code=400, detail="Complete onboarding first – set your target exam date")

    # Deactivate any existing active plan
    db.query(StudyPlan).filter(
        StudyPlan.user_id == user.id, StudyPlan.is_active.is_(True)
    ).update({"is_active": False})

    # Get syllabus topics
    topics = (
        db.query(SyllabusTopic)
        .filter(SyllabusTopic.exam_track == user.exam_track)
        .order_by(SyllabusTopic.stage, SyllabusTopic.paper)
        .all()
    )
    topic_dicts = [
        {
            "paper": t.paper,
            "topic": t.topic,
            "subtopic": t.subtopic,
            "weightage": t.weightage,
        }
        for t in topics
    ]

    # Generate plan
    result = generate_study_plan(
        start_date=payload.start_date,
        end_date=user.target_exam_date,
        daily_hours=user.daily_hours,
        weak_areas=user.weak_areas or {},
        topics=topic_dicts,
    )

    # Save plan
    plan = StudyPlan(
        user_id=user.id,
        title=f"Plan: {payload.start_date} → {user.target_exam_date}",
        start_date=payload.start_date,
        end_date=user.target_exam_date,
        phase=result["phases"][0]["phase"] if result["phases"] else "foundation",
        plan_data={"phases": result["phases"], "summary": result["summary"]},
        is_active=True,
    )
    db.add(plan)
    db.flush()

    # Save daily tasks (first 90 days to avoid massive inserts)
    tasks_to_save = result["daily_tasks"][:90]
    for task_data in tasks_to_save:
        task = DailyTask(
            plan_id=plan.id,
            task_date=task_data["task_date"],
            paper=task_data["paper"],
            topic=task_data["topic"],
            subtopic=task_data["subtopic"],
            hours_allocated=task_data["hours_allocated"],
            task_description=task_data["task_description"],
        )
        db.add(task)

    db.commit()
    db.refresh(plan)

    # Build response
    preview_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.plan_id == plan.id)
        .order_by(DailyTask.task_date)
        .limit(7)
        .all()
    )

    return StudyPlanOut(
        id=plan.id,
        title=plan.title,
        start_date=plan.start_date,
        end_date=plan.end_date,
        phase=plan.phase,
        is_active=plan.is_active,
        total_days=result["summary"]["total_study_hours"],
        tasks_preview=[DailyTaskOut.model_validate(t) for t in preview_tasks],
    )


@router.get("/active", response_model=StudyPlanOut | None)
def get_active_plan(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(StudyPlan)
        .filter(StudyPlan.user_id == user.id, StudyPlan.is_active.is_(True))
        .first()
    )
    if not plan:
        return None

    preview_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.plan_id == plan.id, DailyTask.task_date >= date.today())
        .order_by(DailyTask.task_date)
        .limit(7)
        .all()
    )

    total_tasks = db.query(DailyTask).filter(DailyTask.plan_id == plan.id).count()

    return StudyPlanOut(
        id=plan.id,
        title=plan.title,
        start_date=plan.start_date,
        end_date=plan.end_date,
        phase=plan.phase,
        is_active=plan.is_active,
        total_days=total_tasks,
        tasks_preview=[DailyTaskOut.model_validate(t) for t in preview_tasks],
    )


@router.get("/tasks")
def get_tasks(
    plan_date: date | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get tasks for a specific date (defaults to today)."""
    target = plan_date or date.today()

    tasks = (
        db.query(DailyTask)
        .join(StudyPlan)
        .filter(
            StudyPlan.user_id == user.id,
            StudyPlan.is_active.is_(True),
            DailyTask.task_date == target,
        )
        .all()
    )

    return [DailyTaskOut.model_validate(t) for t in tasks]


@router.patch("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import datetime

    task = (
        db.query(DailyTask)
        .join(StudyPlan)
        .filter(DailyTask.id == task_id, StudyPlan.user_id == user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.is_completed = True
    task.completed_at = datetime.utcnow()
    db.commit()
    return {"id": task_id, "is_completed": True}
