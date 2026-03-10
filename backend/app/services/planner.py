"""Study plan generator with phase-based UPSC preparation logic."""

from datetime import date, timedelta
import math


# Phase definitions with time allocation ratios
PHASES = [
    {
        "name": "foundation",
        "label": "Foundation Building",
        "ratio": 0.30,
        "focus": "NCERTs + core concepts + basic current affairs",
        "task_split": {"concept_learning": 0.50, "practice": 0.25, "revision": 0.15, "current_affairs": 0.10},
    },
    {
        "name": "integration",
        "label": "Advanced Integration",
        "ratio": 0.25,
        "focus": "Standard books + current affairs integration + answer writing",
        "task_split": {"concept_learning": 0.30, "practice": 0.30, "revision": 0.20, "current_affairs": 0.20},
    },
    {
        "name": "prelims_intensive",
        "label": "Prelims Intensive",
        "ratio": 0.20,
        "focus": "MCQ practice + mock analysis + CSAT + revision sprints",
        "task_split": {"concept_learning": 0.10, "practice": 0.50, "revision": 0.25, "current_affairs": 0.15},
    },
    {
        "name": "mains_intensive",
        "label": "Mains Answer Writing",
        "ratio": 0.20,
        "focus": "Daily answer writing + optional depth + essay practice",
        "task_split": {"concept_learning": 0.15, "practice": 0.45, "revision": 0.20, "current_affairs": 0.20},
    },
    {
        "name": "revision",
        "label": "Final Revision",
        "ratio": 0.05,
        "focus": "Rapid revision + weak area reinforcement + mock analysis",
        "task_split": {"concept_learning": 0.05, "practice": 0.35, "revision": 0.50, "current_affairs": 0.10},
    },
]

# Paper-wise topic ordering for balanced coverage
PAPER_CYCLE = ["GS1", "GS2", "GS3", "GS4", "Essay", "GS2-CSAT", "Optional"]


def generate_study_plan(
    start_date: date,
    end_date: date,
    daily_hours: float,
    weak_areas: dict[str, float],
    topics: list[dict],
) -> dict:
    """Generate a comprehensive phase-based study plan."""
    total_days = max((end_date - start_date).days + 1, 1)

    # Sort topics: weak areas first, then by weightage
    scored_topics = []
    for t in topics:
        weakness_score = weak_areas.get(t["topic"], 0.5)
        weightage = t.get("weightage", 5)
        priority = weakness_score * 0.6 + (weightage / 10) * 0.4
        scored_topics.append({**t, "_priority": priority})

    scored_topics.sort(key=lambda x: x["_priority"], reverse=True)

    # Assign phases
    phases_plan = []
    day_cursor = 0
    for phase in PHASES:
        phase_days = max(int(total_days * phase["ratio"]), 1)
        if day_cursor + phase_days > total_days:
            phase_days = total_days - day_cursor
        if phase_days <= 0:
            continue

        phases_plan.append({
            "phase": phase["name"],
            "label": phase["label"],
            "start_day": day_cursor,
            "end_day": day_cursor + phase_days - 1,
            "days": phase_days,
            "focus": phase["focus"],
            "task_split": phase["task_split"],
        })
        day_cursor += phase_days

    # Generate daily tasks
    daily_tasks = []
    topic_idx = 0
    for phase_info in phases_plan:
        phase = next(p for p in PHASES if p["name"] == phase_info["phase"])
        split = phase["task_split"]

        for day_offset in range(phase_info["days"]):
            actual_day = phase_info["start_day"] + day_offset
            task_date = start_date + timedelta(days=actual_day)

            # Rotate through topics with paper-balanced coverage
            topic = scored_topics[topic_idx % len(scored_topics)] if scored_topics else {
                "paper": "GS1",
                "topic": "General Studies",
                "subtopic": "Revision",
            }
            topic_idx += 1

            # Build task description with time allocations
            tasks = []
            for activity, ratio in split.items():
                hrs = round(daily_hours * ratio, 1)
                label = activity.replace("_", " ").title()
                tasks.append(f"{label}: {hrs}h")

            daily_tasks.append({
                "task_date": task_date,
                "paper": topic.get("paper", "GS1"),
                "topic": topic.get("topic", "General Studies"),
                "subtopic": topic.get("subtopic", ""),
                "hours_allocated": daily_hours,
                "phase": phase_info["phase"],
                "task_description": f"[{phase_info['label']}] Focus: {topic.get('topic', 'Review')} – {' | '.join(tasks)}",
                "is_completed": False,
            })

    return {
        "phases": phases_plan,
        "daily_tasks": daily_tasks,
        "total_days": total_days,
        "summary": {
            "total_study_hours": round(total_days * daily_hours, 1),
            "topics_covered": len(set(t.get("topic") for t in scored_topics)),
            "phases_count": len(phases_plan),
        },
    }
