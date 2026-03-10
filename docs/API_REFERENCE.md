# 📡 ParikshaMitra – API Reference

> **Base URL**: `http://localhost:8000`  
> **Auth**: JWT Bearer token in `Authorization` header  
> **Interactive docs**: `GET /docs` (Swagger) or `GET /redoc` (ReDoc)

---

## Table of Contents

1. [Health & Meta](#1-health--meta)
2. [Authentication](#2-authentication)
3. [Syllabus](#3-syllabus)
4. [Teaching Engine](#4-teaching-engine)
5. [Quiz](#5-quiz)
6. [Current Affairs](#6-current-affairs)
7. [Answer Evaluation](#7-answer-evaluation)
8. [Spaced Repetition](#8-spaced-repetition)
9. [Study Plans](#9-study-plans)
10. [Analytics](#10-analytics)

---

## 1. Health & Meta

### `GET /`
Root endpoint.

**Response** `200`:
```json
{
  "app": "ParikshaMitra – AI UPSC Tutor",
  "version": "0.1.0",
  "docs": "/docs"
}
```

### `GET /health`
Health check.

**Response** `200`:
```json
{
  "status": "healthy"
}
```

---

## 2. Authentication

### `POST /auth/register`
Create a new user account.

**Request Body**:
```json
{
  "full_name": "Arjun Sharma",       // min 2, max 120 chars
  "email": "arjun@example.com",      // min 5, max 190 chars
  "password": "SecurePass123"        // min 8, max 128 chars
}
```

**Response** `201`:
```json
{
  "access_token": "eyJhbG...",
  "refresh_token": "eyJhbG...",
  "token_type": "bearer"
}
```

**Errors**: `409` (email already registered), `422` (validation error)

---

### `POST /auth/login`
Authenticate and get tokens.

**Request Body**:
```json
{
  "email": "arjun@example.com",
  "password": "SecurePass123"
}
```

**Response** `200`: Same as register response.

**Errors**: `401` (invalid credentials)

---

### `GET /auth/profile` 🔒
Get current user profile.

**Headers**: `Authorization: Bearer <access_token>`

**Response** `200`:
```json
{
  "id": 1,
  "full_name": "Arjun Sharma",
  "email": "arjun@example.com",
  "preferred_language": "english",
  "exam_track": "UPSC_CSE",
  "target_exam_date": "2026-06-01",
  "daily_hours": 6.0,
  "level": "beginner",
  "is_premium": false,
  "onboarding_complete": true,
  "optional_subject": null
}
```

---

### `PUT /auth/onboard` 🔒
Complete onboarding / update study profile.

**Request Body**:
```json
{
  "preferred_language": "english",   // "english" | "hindi" | "hinglish"
  "exam_track": "UPSC_CSE",
  "target_exam_date": "2026-06-01",
  "daily_hours": 6,                 // 1–16
  "level": "beginner",              // "beginner" | "intermediate" | "exam-ready"
  "weak_areas": {
    "Polity": 0.8,
    "Economy": 0.6
  },
  "optional_subject": "Geography"   // optional
}
```

**Response** `200`: Updated UserProfile

---

### `POST /auth/refresh`
Get a new access token using a refresh token.

**Request Body**:
```json
{
  "refresh_token": "eyJhbG..."
}
```

**Response** `200`:
```json
{
  "access_token": "eyJhbG...",
  "refresh_token": "eyJhbG...",
  "token_type": "bearer"
}
```

**Errors**: `401` (invalid/expired refresh token)

---

## 3. Syllabus

### `GET /syllabus/tree` 🔒
Get the full syllabus organized as a tree.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `stage` | string | – | Filter by "Prelims" or "Mains" |
| `paper` | string | – | Filter by paper (e.g., "GS1") |

**Response** `200`:
```json
{
  "Prelims": {
    "GS1": [
      {
        "id": 1,
        "stage": "Prelims",
        "paper": "GS1",
        "topic": "History of India",
        "subtopic": "Indian National Movement, Ancient & Medieval India",
        "weightage": 8,
        "recommended_hours": 10.0
      }
    ]
  },
  "Mains": {
    "GS1": [...],
    "GS2": [...]
  }
}
```

---

### `GET /syllabus/search` 🔒
Search syllabus topics.

**Query Parameters**:
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `q` | string | Yes | Search query (min 2 chars) |

**Response** `200`: Array of matching `SyllabusTopicOut`

**Errors**: `400` (query too short)

---

## 4. Teaching Engine

### `POST /teach/explain` 🔒
Get an AI-powered explanation of a UPSC topic.

**Request Body**:
```json
{
  "topic": "Fundamental Rights",
  "level": "beginner",              // "beginner" | "intermediate" | "exam-ready"
  "language": "english",            // "english" | "hindi" | "hinglish"
  "follow_up": "What about Article 32?"  // optional
}
```

**Response** `200`:
```json
{
  "topic": "Fundamental Rights",
  "level": "beginner",
  "language": "english",
  "explanation": "Fundamental Rights are enshrined in Part III...",
  "key_points": [
    "Articles 14-32 of the Indian Constitution",
    "Right to Equality (Article 14-18)"
  ],
  "examples": [
    "Kesavananda Bharati case (1973) – basic structure doctrine"
  ],
  "exam_tips": [
    "Focus on landmark Supreme Court judgments"
  ],
  "follow_up_supported": true
}
```

---

## 5. Quiz

### `POST /quiz/generate` 🔒
Generate UPSC-caliber MCQs.

**Request Body**:
```json
{
  "topic": "Polity",
  "paper": "GS2",
  "difficulty": "medium",           // "easy" | "medium" | "hard"
  "num_questions": 5,               // 1–25
  "include_pyq": true               // include Previous Year Questions
}
```

**Response** `200`:
```json
{
  "questions": [
    {
      "id": null,
      "question": "Consider the following statements...",
      "options": [
        {"key": "A", "text": "1 only"},
        {"key": "B", "text": "2 only"},
        {"key": "C", "text": "Both 1 and 2"},
        {"key": "D", "text": "Neither 1 nor 2"}
      ],
      "correct_key": "C",
      "explanation": "Both statements are correct because...",
      "difficulty": "medium",
      "topic": "Polity",
      "is_pyq": false,
      "pyq_year": null
    }
  ]
}
```

---

### `POST /quiz/submit` 🔒
Submit quiz answers and get scored results.

**Request Body**:
```json
{
  "topic": "Polity",
  "paper": "GS2",
  "difficulty": "medium",
  "answers": [
    {"question_id": 1, "selected": "A", "correct": "A", "concept": "Polity"},
    {"question_id": 2, "selected": "B", "correct": "C", "concept": "Governance"}
  ],
  "time_taken_seconds": 300
}
```

**Response** `200`:
```json
{
  "score": 0.5,
  "total": 2,
  "correct": 1,
  "accuracy_pct": 50.0,
  "topic": "Polity",
  "weak_concepts": ["Governance"]
}
```

---

## 6. Current Affairs

### `GET /current-affairs/daily` 🔒
Get today's curated current affairs brief.

**Response** `200`:
```json
{
  "date": "2025-01-15",
  "items": [
    {
      "id": 0,
      "source": "The Hindu",
      "title": "Supreme Court upholds federal structure...",
      "summary": "The Supreme Court in its landmark ruling...",
      "detailed_analysis": "",
      "syllabus_links": ["Mains GS2: Federalism"],
      "tags": ["polity", "federalism"],
      "published_on": "2025-01-15"
    }
  ],
  "mcqs": [...],
  "reading_time_minutes": 8
}
```

---

### `GET /current-affairs/archive` 🔒
Browse past current affairs.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `start_date` | date | 30 days ago | Start of date range |
| `end_date` | date | today | End of date range |
| `source` | string | – | Filter by source |
| `limit` | int | 50 | Max results |

**Response** `200`: Array of `CurrentAffairOut`

---

## 7. Answer Evaluation

### `POST /answers/evaluate` 🔒
Submit a UPSC Mains answer for AI evaluation.

**Request Body**:
```json
{
  "question_text": "Discuss the significance of judicial activism in India.",
  "topic": "Polity",
  "paper": "GS2",
  "answer_text": "Judicial activism refers to the proactive role...",
  "word_limit": 150,
  "is_handwritten": false
}
```

**Response** `200`:
```json
{
  "scores": {
    "relevance": 7.5,
    "structure": 6.0,
    "content_depth": 5.5,
    "examples": 4.0,
    "language": 7.0,
    "word_limit": 8.0,
    "total": 6.3
  },
  "word_count": 145,
  "feedback": "Overall score: 6.3/10. Decent attempt. Improve structure and add more specific Indian examples.",
  "strengths": [
    "Answer addresses the question's core demand.",
    "Answer has substantive content to work with."
  ],
  "improvements": [
    "Include at least 2-3 specific Indian examples: constitutional articles, committee reports, government schemes, or recent data.",
    "Use clear Introduction → Body (with headings) → Conclusion → Way Forward structure."
  ],
  "model_answer": ""
}
```

**Errors**: `422` (answer too short — must be ≥20 words)

---

### `GET /answers/history` 🔒
Get past answer evaluations.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `topic` | string | – | Filter by topic |
| `limit` | int | 20 | Max results |

**Response** `200`: Array of evaluation records

---

## 8. Spaced Repetition

### `POST /revision/cards` 🔒
Create a new revision card.

**Request Body**:
```json
{
  "front": "What is Article 370?",
  "back": "Article 370 granted special autonomous status to J&K...",
  "topic": "Polity",
  "card_type": "concept"            // "concept" | "current_affair" | "pyq"
}
```

**Response** `201`:
```json
{
  "id": 1,
  "card_type": "concept",
  "front": "What is Article 370?",
  "back": "Article 370 granted special autonomous status to J&K...",
  "topic": "Polity",
  "next_review_on": "2025-01-16",
  "interval_days": 1,
  "repetitions": 0
}
```

---

### `GET /revision/due` 🔒
Get cards due for review today.

**Response** `200`: Array of `RevisionCardOut`

---

### `POST /revision/review` 🔒
Submit a review result (SM-2 algorithm update).

**Request Body**:
```json
{
  "card_id": 1,
  "quality": 4                      // 0 (forgot) to 5 (perfect)
}
```

**Response** `200`: Updated `RevisionCardOut` with new interval and next review date

**Quality Scale**:
| Quality | Meaning | Effect |
|---------|---------|--------|
| 0 | Complete blackout | Reset: interval=1, reps=0 |
| 1 | Almost forgot | Reset: interval=1, reps=0 |
| 2 | Barely remembered | Reset: interval=1, reps=0 |
| 3 | Recalled with difficulty | Interval grows |
| 4 | Good recall | Interval grows + ease increases |
| 5 | Perfect recall | Interval grows + ease increases significantly |

---

### `GET /revision/stats` 🔒
Get revision statistics.

**Response** `200`:
```json
{
  "total_cards": 42,
  "due_today": 5,
  "mastered": 15,
  "learning": 27,
  "avg_ease_factor": 2.5,
  "topic_breakdown": {
    "Polity": 12,
    "Economy": 8
  }
}
```

---

## 9. Study Plans

### `POST /plans/generate` 🔒
Generate a personalised study plan. Requires completed onboarding.

**Request Body**:
```json
{
  "start_date": "2025-01-15"        // defaults to today
}
```

**Response** `200`:
```json
{
  "id": 1,
  "title": "Plan: 2025-01-15 → 2026-06-01",
  "start_date": "2025-01-15",
  "end_date": "2026-06-01",
  "phase": "foundation",
  "is_active": true,
  "total_days": 503,
  "tasks_preview": [
    {
      "id": 1,
      "task_date": "2025-01-15",
      "paper": "GS2",
      "topic": "Polity",
      "subtopic": "Constitution, governance...",
      "hours_allocated": 6.0,
      "task_description": "[Foundation Building] Focus: Polity – Concept Learning: 3.0h | Practice: 1.5h | Revision: 0.9h | Current Affairs: 0.6h",
      "is_completed": false
    }
  ]
}
```

**Errors**: `400` (onboarding not complete)

---

### `GET /plans/active` 🔒
Get the currently active study plan.

**Response** `200`: `StudyPlanOut` (same as above)

**Errors**: `404` (no active plan)

---

### `GET /plans/tasks` 🔒
Get daily tasks, optionally filtered by date.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `plan_date` | date | today | Get tasks for this date |

**Response** `200`: Array of `DailyTaskOut`

---

### `PATCH /plans/tasks/{task_id}/complete` 🔒
Mark a task as completed.

**Response** `200`: Updated `DailyTaskOut` with `is_completed: true`

**Errors**: `404` (task not found)

---

## 10. Analytics

### `GET /analytics/summary` 🔒
Get dashboard analytics summary.

**Response** `200`:
```json
{
  "user_id": 1,
  "readiness": "moderate",          // "low" | "moderate" | "high"
  "readiness_score": 45.6,
  "total_quizzes": 12,
  "total_answers_evaluated": 8,
  "cards_due_today": 5,
  "weak_topics": [
    {"topic": "Economy", "paper": "GS3", "avg_score": 0.35, "attempts": 3}
  ],
  "strong_topics": [
    {"topic": "Polity", "paper": "GS2", "avg_score": 0.85, "attempts": 5}
  ],
  "daily_streak": 7,
  "study_hours_this_week": 24.5
}
```

---

### `GET /analytics/topic-progress` 🔒
Get per-topic quiz performance.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `paper` | string | – | Filter by GS paper |

**Response** `200`:
```json
[
  {"topic": "Polity", "paper": "GS2", "avg_score": 0.85, "attempts": 5},
  {"topic": "Economy", "paper": "GS3", "avg_score": 0.35, "attempts": 3}
]
```

---

### `GET /analytics/answer-trends` 🔒
Get answer evaluation score trends over time.

**Response** `200`:
```json
[
  {
    "date": "2025-01-15",
    "topic": "Polity",
    "total_score": 6.5,
    "relevance": 7.0,
    "structure": 6.0
  }
]
```

---

## Authentication Guide

All endpoints marked with 🔒 require JWT authentication.

**Steps:**
1. Register or login to get tokens
2. Include the access token in every request:
   ```
   Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   ```
3. When access token expires (24h), use refresh token to get a new one
4. Refresh tokens last 30 days

**Error Responses:**
- `403`: No token provided
- `401`: Invalid or expired token
- `422`: Validation error (with detail array)
