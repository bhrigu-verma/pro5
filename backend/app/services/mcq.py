"""MCQ generation – question bank access and fallback generator."""

from sqlalchemy.orm import Session

from ..models import Question, SyllabusTopic


def get_questions_from_bank(
    db: Session,
    topic: str,
    difficulty: str = "medium",
    num_questions: int = 5,
    include_pyq: bool = False,
) -> list[dict]:
    """Fetch questions from the DB question bank."""
    query = (
        db.query(Question)
        .join(SyllabusTopic, Question.syllabus_topic_id == SyllabusTopic.id, isouter=True)
        .filter(
            Question.difficulty == difficulty,
            Question.question_type == "mcq",
            (SyllabusTopic.topic.ilike(f"%{topic}%")) | (Question.question_text.ilike(f"%{topic}%")),
        )
    )
    if not include_pyq:
        query = query.filter(Question.is_pyq.is_(False))

    rows = query.limit(num_questions).all()

    return [
        {
            "id": row.id,
            "question": row.question_text,
            "options": row.options or {},
            "correct_key": row.correct_answer,
            "explanation": row.explanation,
            "difficulty": row.difficulty,
            "topic": topic,
            "is_pyq": row.is_pyq,
            "pyq_year": row.year,
        }
        for row in rows
    ]


# ── PYQ Bank (Previous Year Questions) ────────────────────────────────────────
# These are structured representations of actual UPSC CSE Prelims PYQs.
# In production, this would be a large seeded database table.

SAMPLE_PYQS = [
    {
        "question": "With reference to the Parliament of India, consider the following statements:\n1. A money bill can be introduced only in the Lok Sabha.\n2. The Rajya Sabha can amend a money bill.\nWhich of the above statements is/are correct?",
        "options": {"A": "1 only", "B": "2 only", "C": "Both 1 and 2", "D": "Neither 1 nor 2"},
        "correct_key": "A",
        "explanation": "Statement 1 is correct (Article 109). Statement 2 is incorrect – Rajya Sabha can only suggest amendments to a money bill, which Lok Sabha may or may not accept. Rajya Sabha cannot amend a money bill.",
        "topic": "Indian Polity",
        "difficulty": "medium",
        "year": 2023,
    },
    {
        "question": "Consider the following statements about the Election Commission of India:\n1. It is a multi-member body.\n2. The Chief Election Commissioner can be removed by the President on the recommendation of the Supreme Court.\nWhich of the above is/are correct?",
        "options": {"A": "1 only", "B": "2 only", "C": "Both 1 and 2", "D": "Neither 1 nor 2"},
        "correct_key": "A",
        "explanation": "Statement 1 is correct – the ECI currently has 3 members. Statement 2 is incorrect – the CEC can only be removed through impeachment process (same as Supreme Court judge), not by President on SC recommendation.",
        "topic": "Indian Polity",
        "difficulty": "medium",
        "year": 2022,
    },
    {
        "question": "Which of the following is/are the function(s) of the Cabinet Secretariat?\n1. Preparation of agenda for Cabinet meetings\n2. Administration of the Rules of Business\n3. Facilitating consensus among Ministries\nSelect the correct answer:",
        "options": {"A": "1 and 2 only", "B": "2 and 3 only", "C": "1 and 3 only", "D": "1, 2 and 3"},
        "correct_key": "D",
        "explanation": "All three are functions of the Cabinet Secretariat. It prepares agendas, administers the Government of India (Transaction of Business) Rules, and acts as a coordination body facilitating inter-ministerial consensus.",
        "topic": "Governance",
        "difficulty": "hard",
        "year": 2021,
    },
]


def get_sample_pyqs(topic: str, num: int = 5) -> list[dict]:
    """Return matching PYQs from the sample bank."""
    matching = [q for q in SAMPLE_PYQS if topic.lower() in q["topic"].lower()]
    return matching[:num]
