# 📊 ParikshaMitra – Database Schema Reference

> **ORM**: SQLAlchemy 2.0.36 with Mapped columns  
> **Dev DB**: SQLite with WAL mode + FK enforcement  
> **Prod DB**: PostgreSQL (swap via `DATABASE_URL`)  
> **Source**: `backend/app/models.py` (238 lines, 9 models)

---

## Entity Relationship Diagram

```
users (1) ──→ (N) study_plans (1) ──→ (N) daily_tasks
users (1) ──→ (N) quiz_attempts
users (1) ──→ (N) revision_cards
users (1) ──→ (N) answer_evaluations

syllabus_topics (1) ──→ (N) questions

current_affair_items (standalone, no FK)
```

---

## Table: `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, indexed | Auto-increment primary key |
| `full_name` | String(120) | NOT NULL | Display name |
| `email` | String(190) | UNIQUE, indexed | Login identifier |
| `hashed_password` | String(256) | NOT NULL | bcrypt hash |
| `is_active` | Boolean | default=True | Account status |
| `is_premium` | Boolean | default=False | Subscription status |
| `preferred_language` | String(20) | default="english" | english / hindi / hinglish |
| `exam_track` | String(50) | default="UPSC_CSE" | Target exam |
| `target_exam_date` | Date | nullable | Set during onboarding |
| `daily_hours` | Float | default=4.0 | Study hours per day |
| `level` | String(20) | default="beginner" | beginner / intermediate / exam-ready |
| `weak_areas` | JSON | nullable, default={} | `{"Polity": 0.8, "Economy": 0.6}` |
| `optional_subject` | String(100) | nullable | Optional subject choice |
| `onboarding_complete` | Boolean | default=False | Has completed onboarding? |
| `created_at` | DateTime | default=utcnow | Registration timestamp |
| `updated_at` | DateTime | default=utcnow, onupdate | Last profile update |

**Relationships**: `plans`, `quiz_attempts`, `revision_cards`, `evaluations` (all cascade delete)

---

## Table: `syllabus_topics`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `exam_track` | String(50) | indexed | e.g., "UPSC_CSE" |
| `stage` | String(30) | indexed | "Prelims" or "Mains" |
| `paper` | String(60) | indexed | "GS1", "GS2", "GS2-CSAT", "GS3", "GS4", "Essay", "Optional" |
| `topic` | String(255) | indexed | Main topic name |
| `subtopic` | String(500) | NOT NULL | Detailed subtopic |
| `weightage` | Integer | default=5 | 1–10 relative importance |
| `recommended_hours` | Float | default=6.0 | Suggested study hours |
| `source_url` | String(500) | NOT NULL | UPSC official source URL |
| `source_note` | Text | NOT NULL | Source description |

**Indexes**: Composite `(exam_track, stage, paper)`  
**Relationships**: `questions` (cascade delete)  
**Seed data**: 41 rows (14 Prelims + 27 Mains topics) + 26 optional subjects

---

## Table: `questions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `syllabus_topic_id` | Integer | FK→syllabus_topics, nullable | Links to syllabus |
| `exam_track` | String(50) | indexed, default="UPSC_CSE" | Target exam |
| `question_type` | String(20) | default="mcq" | "mcq" or "subjective" |
| `difficulty` | String(20) | default="medium" | "easy", "medium", "hard" |
| `question_text` | Text | NOT NULL | Full question text |
| `options` | JSON | nullable | `{"A": "...", "B": "...", "C": "...", "D": "..."}` |
| `correct_answer` | String(500) | NOT NULL | Correct answer key or text |
| `explanation` | Text | NOT NULL | Detailed explanation |
| `tags` | JSON | nullable | `["polity", "article-356"]` |
| `year` | Integer | nullable | PYQ year if applicable |
| `is_pyq` | Boolean | default=False | Previous Year Question? |
| `created_at` | DateTime | default=utcnow | Creation timestamp |

---

## Table: `study_plans`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `user_id` | Integer | FK→users, indexed | Plan owner |
| `title` | String(255) | default="My Study Plan" | e.g., "Plan: 2025-01-15 → 2026-06-01" |
| `start_date` | Date | NOT NULL | Plan start |
| `end_date` | Date | NOT NULL | Target exam date |
| `phase` | String(30) | default="foundation" | Current phase name |
| `plan_data` | JSON | default={} | `{"phases": [...], "summary": {...}}` |
| `is_active` | Boolean | default=True | Only one active per user |
| `created_at` | DateTime | default=utcnow | Creation timestamp |

**Relationships**: `daily_tasks` (cascade delete)

---

## Table: `daily_tasks`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `plan_id` | Integer | FK→study_plans, indexed | Parent plan |
| `task_date` | Date | indexed | Scheduled date |
| `paper` | String(60) | NOT NULL | "GS1", "GS2", etc. |
| `topic` | String(255) | NOT NULL | Topic name |
| `subtopic` | String(500) | NOT NULL | Subtopic detail |
| `hours_allocated` | Float | NOT NULL | Hours for this task |
| `task_description` | Text | NOT NULL | Full task description |
| `is_completed` | Boolean | default=False | Completion status |
| `completed_at` | DateTime | nullable | Completion timestamp |

---

## Table: `quiz_attempts`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `user_id` | Integer | FK→users, indexed | Quiz taker |
| `topic` | String(255) | indexed | Quiz topic |
| `paper` | String(60) | default="GS1" | GS paper |
| `score` | Float | NOT NULL | Score (0.0–1.0 ratio) |
| `total_questions` | Integer | NOT NULL | Number of questions |
| `correct_count` | Integer | default=0 | Correct answers |
| `difficulty` | String(20) | default="medium" | Quiz difficulty |
| `time_taken_seconds` | Integer | default=0 | Duration |
| `answers_detail` | JSON | nullable | Full answer breakdown |
| `created_at` | DateTime | default=utcnow | Attempt timestamp |

**Indexes**: Composite `(user_id, topic)`

---

## Table: `revision_cards`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `user_id` | Integer | FK→users, indexed | Card owner |
| `card_type` | String(40) | default="concept" | "concept", "current_affair", "pyq" |
| `front` | Text | NOT NULL | Question / prompt |
| `back` | Text | NOT NULL | Answer / explanation |
| `topic` | String(255) | indexed | Topic name |
| `next_review_on` | Date | NOT NULL | Next review date (SM-2) |
| `interval_days` | Integer | default=1 | Current interval |
| `ease_factor` | Float | default=2.5 | SM-2 easiness factor (≥1.3) |
| `repetitions` | Integer | default=0 | Consecutive correct recalls |
| `created_at` | DateTime | default=utcnow | Creation timestamp |

**Indexes**: Composite `(user_id, next_review_on)`

---

## Table: `current_affair_items`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `source` | String(100) | indexed | "The Hindu", "PIB", "PRS" |
| `url` | String(500) | default="" | Source article URL |
| `title` | String(300) | NOT NULL | Article title |
| `summary` | Text | NOT NULL | 80–120 word exam summary |
| `detailed_analysis` | Text | default="" | 200-word mains analysis |
| `syllabus_links` | JSON | nullable | `["Mains GS2: Governance"]` |
| `tags` | JSON | nullable | `["governance", "federalism"]` |
| `published_on` | Date | indexed | Publication date |
| `created_at` | DateTime | default=utcnow | Ingestion timestamp |

---

## Table: `answer_evaluations`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK | Auto-increment |
| `user_id` | Integer | FK→users, indexed | Evaluee |
| `question_text` | Text | default="" | The question |
| `topic` | String(255) | NOT NULL | Topic name |
| `paper` | String(60) | default="GS1" | GS paper |
| `answer_text` | Text | NOT NULL | Student's answer |
| `is_handwritten` | Boolean | default=False | Handwritten submission? |
| `image_path` | String(500) | nullable | OCR image path (future) |
| `score_relevance` | Float | default=0 | 0–10 |
| `score_structure` | Float | default=0 | 0–10 |
| `score_content_depth` | Float | default=0 | 0–10 |
| `score_examples` | Float | default=0 | 0–10 |
| `score_language` | Float | default=0 | 0–10 |
| `score_word_limit` | Float | default=0 | 0–10 |
| `total_score` | Float | default=0 | Average of 6 dimensions |
| `feedback` | Text | default="" | Overall feedback |
| `model_answer` | Text | default="" | Model answer for comparison |
| `word_count` | Integer | default=0 | Actual word count |
| `created_at` | DateTime | default=utcnow | Evaluation timestamp |

---

## Indexing Strategy

| Index | Table | Columns | Purpose |
|-------|-------|---------|---------|
| Primary | All | `id` | Row lookup |
| `ix_users_email` | users | `email` UNIQUE | Login lookup |
| `ix_syllabus_track_stage_paper` | syllabus_topics | `(exam_track, stage, paper)` | Syllabus filtering |
| `ix_syllabus_topic` | syllabus_topics | `topic` | Topic search |
| `ix_quiz_user_topic` | quiz_attempts | `(user_id, topic)` | Analytics queries |
| `ix_revision_user_next` | revision_cards | `(user_id, next_review_on)` | Due card lookup |
| `ix_ca_published` | current_affair_items | `published_on` | Date-range queries |
| `ix_ca_source` | current_affair_items | `source` | Source filtering |

---

## Migration Notes

- **Current**: SQLAlchemy `Base.metadata.create_all()` auto-creates tables at startup
- **Production**: Use Alembic for schema migrations
- **PostgreSQL switch**: Change `DATABASE_URL` to `postgresql://user:pass@host/db`
- **JSON columns**: Work natively in both SQLite (TEXT) and PostgreSQL (JSONB)
