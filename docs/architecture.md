# 🏗️ ParikshaMitra – Architecture Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                              │
│   React 18 + TypeScript 5.7 + Vite 6 + Tailwind CSS 3.4           │
│   SPA with protected routes, JWT auth, responsive design           │
│   Port: 5173 (dev)                                                 │
├─────────────────────────────────────────────────────────────────────┤
│                          API LAYER                                 │
│   FastAPI 0.115.6 (ASGI) with automatic OpenAPI docs               │
│   9 routers, JWT middleware, CORS, lifespan events                 │
│   Port: 8000                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                       SERVICE LAYER                                │
│   ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐            │
│   │  Auth   │ │   LLM    │ │ Planner  │ │ Evaluator │            │
│   │Service  │ │ Service  │ │ Service  │ │  Service  │            │
│   └─────────┘ └──────────┘ └──────────┘ └───────────┘            │
│   ┌─────────┐ ┌──────────┐ ┌──────────┐                          │
│   │  MCQ    │ │ Current  │ │ Spaced   │                          │
│   │ Service │ │ Affairs  │ │Repetition│                          │
│   └─────────┘ └──────────┘ └──────────┘                          │
├─────────────────────────────────────────────────────────────────────┤
│                        DATA LAYER                                  │
│   SQLAlchemy 2.0.36 ORM  →  SQLite (dev) / PostgreSQL (prod)      │
│   9 models, WAL mode, FK enforcement, JSON columns                 │
│   41 seed syllabus rows + 26 optional subjects                     │
├─────────────────────────────────────────────────────────────────────┤
│                     EXTERNAL SERVICES                              │
│   OpenAI API (gpt-4o-mini) — graceful fallback when unconfigured   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
pro5/
├── backend/
│   └── app/
│       ├── config.py               # Pydantic Settings (env/.env)
│       ├── db.py                   # SQLAlchemy engine, SessionLocal, get_db
│       ├── main.py                 # FastAPI app, lifespan, router mounts
│       ├── models.py               # 9 ORM models (238 lines)
│       ├── schemas.py              # ~25 Pydantic request/response schemas
│       ├── seed.py                 # Syllabus seeder (41 UPSC topics)
│       ├── routers/                # 9 API routers
│       │   ├── auth.py             # Register, login, profile, onboarding, refresh
│       │   ├── syllabus.py         # Syllabus tree, search
│       │   ├── plans.py            # Generate/manage study plans
│       │   ├── teach.py            # AI-powered explanations
│       │   ├── quiz.py             # MCQ generation & submission
│       │   ├── current_affairs.py  # Daily brief & archive
│       │   ├── answers.py          # Answer evaluation
│       │   ├── revision.py         # Spaced repetition cards
│       │   └── analytics.py        # Dashboard summary & trends
│       └── services/               # 7 business-logic services
│           ├── auth.py             # Password hashing, JWT tokens
│           ├── deps.py             # FastAPI dependency: get_current_user
│           ├── llm.py              # OpenAI wrapper, UPSC system prompt
│           ├── planner.py          # 5-phase plan generator
│           ├── evaluator.py        # Heuristic answer scorer
│           ├── mcq.py              # Question bank + PYQ samples
│           ├── current_affairs.py  # Sample news items
│           └── spaced_repetition.py # SM-2 algorithm
├── frontend/
│   ├── src/
│   │   ├── App.tsx                 # Routes, AuthProvider
│   │   ├── api.ts                  # Axios client with JWT interceptor
│   │   ├── AuthContext.tsx         # React context for auth state
│   │   ├── Layout.tsx              # Sidebar + topbar shell
│   │   └── pages/                  # 12 page components
│   │       ├── Landing.tsx         # Public landing page
│   │       ├── Login.tsx / Register.tsx
│   │       ├── Onboarding.tsx      # Profile setup wizard
│   │       ├── Dashboard.tsx       # Analytics summary
│   │       ├── Syllabus.tsx        # Interactive syllabus tree
│   │       ├── Teach.tsx           # AI explanation engine
│   │       ├── Quiz.tsx            # MCQ practice
│   │       ├── CurrentAffairs.tsx  # Daily brief view
│   │       ├── AnswerPractice.tsx  # Answer writing + evaluation
│   │       ├── Revision.tsx        # Spaced repetition cards
│   │       └── StudyPlan.tsx       # Plan viewer + task tracker
│   ├── package.json, tailwind.config.js, tsconfig*.json, vite.config.ts
├── tests/test_api.py               # 25 pytest functions
├── docs/                           # This documentation
├── docker-compose.yml, Dockerfile
├── pyproject.toml, requirements.txt, .env.example, .gitignore, README.md
```

---

## Data Flows

### Authentication
```
Client ── POST /auth/register ──→ validate schema → hash_password → INSERT user
Client ── POST /auth/login ─────→ verify_password → create_tokens → return JWT pair
Client ── GET  /auth/profile ───→ get_current_user → decode_token → SELECT user
Client ── POST /auth/refresh ───→ decode_token(refresh) → create_access → return new JWT
```

### Teaching Engine
```
Client ── POST /teach/explain ──→ validate level ──→ _chat_json(UPSC_PROMPT)
                                                   ├── GPT-4o-mini response  OR
                                                   └── heuristic fallback (no API key)
```

### Quiz Pipeline
```
Client ── POST /quiz/generate ──→ get_from_bank(DB) + get_sample_pyqs(static) + generate_mcqs(LLM)
Client ── POST /quiz/submit ────→ calculate score → INSERT quiz_attempt → return QuizResult
```

### Answer Evaluation
```
Client ── POST /answers/evaluate ──→ word_count < 20? reject(422)
                                   ├── try LLM eval (6-dimension scoring)
                                   └── OR heuristic eval (DIRECTIVE_WORDS + QUALITY_INDICATORS)
                                   → INSERT answer_evaluation → return EvaluationResponse
```

### Spaced Repetition
```
Client ── POST /revision/cards ──→ INSERT card (next_review = today + 1)
Client ── POST /revision/review ─→ sm2_update(quality)
                                   ├── quality ≥ 3: interval grows by ease_factor
                                   └── quality < 3: reset to interval=1, reps=0
                                   → UPDATE card → return updated card
Client ── GET  /revision/due ────→ SELECT WHERE next_review_on ≤ today
```

### Study Plan Generation
```
Client ── POST /plans/generate ──→ check onboarding → deactivate old plan
   → planner.generate_study_plan(5 phases, weak areas, syllabus topics)
   → INSERT study_plan + INSERT daily_tasks (first 90 days)
   → return StudyPlanOut with tasks_preview
```

---

## Key Design Decisions

### 1. Graceful LLM Fallback
Every LLM-dependent feature has a **heuristic fallback** that activates when `OPENAI_API_KEY` is empty:
- **Teaching**: Returns structured placeholder content
- **Quiz generation**: Creates pattern-based UPSC-style MCQs
- **Answer evaluation**: Uses keyword-matching heuristics with UPSC-specific quality indicators
- **Current affairs**: Serves 3 pre-seeded sample items (The Hindu, PIB, PRS)

### 2. SM-2 Spaced Repetition (Adapted for UPSC)
- **180-day cap** on intervals (prevents cards from going dormant during exam cycle)
- **UPSC-specific buckets**: current_affairs [1,3,7,15,30], static_concept [1,3,7,15,30,60], pyq_pattern [1,7,30,60,120], ethics_case [1,3,7,14,30]
- Quality scale: 0 (complete blackout) to 5 (perfect recall)
- Ease factor minimum: 1.3

### 3. 5-Phase Study Plan
| Phase | Allocation | Focus |
|-------|-----------|-------|
| Foundation | 30% | NCERTs, core concepts, basic CA |
| Integration | 25% | Standard books, CA integration, answer writing |
| Prelims Intensive | 20% | MCQ practice, CSAT, mock analysis |
| Mains Intensive | 20% | Daily answer writing, optional depth, essays |
| Final Revision | 5% | Rapid revision, weak area reinforcement |

### 4. SQLite → PostgreSQL Ready
- SQLite with WAL mode and FK enforcement for development
- `DATABASE_URL` env var switches to PostgreSQL in production
- All queries use SQLAlchemy ORM (zero raw SQL)

### 5. JWT Token Strategy
- **Access token**: 24-hour expiry, used for all API calls
- **Refresh token**: 30-day expiry, used to obtain new access tokens
- Tokens carry `sub` (user ID) and `type` (access/refresh) claims
- HTTPBearer security scheme in OpenAPI

### 6. Answer Evaluation – 6-Dimension Scoring
Each answer is scored on 6 dimensions (0–10 each):
1. **Relevance** – Does it address the question's directive word?
2. **Structure** – Introduction → Body → Conclusion → Way Forward?
3. **Content Depth** – Concepts, analysis, reforms
4. **Examples** – Indian examples, constitutional articles, committee reports, data
5. **Language** – Formal, precise, UPSC-appropriate
6. **Word Limit** – Adherence to target ±10%

### 7. Expandability to JEE/NEET/CA
- `exam_track` dimension in all syllabus, question, and performance entities
- Reuse planner, quiz, revision, and analytics engines
- Swap content ontologies and rubric templates per exam

---

## Configuration Reference

All settings in `backend/app/config.py` via environment variables or `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./pariksha_mitra.db` | Database connection string |
| `SECRET_KEY` | `CHANGE-ME-...` | JWT signing key (**change in production!**) |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` (24h) | Access token TTL |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | `43200` (30d) | Refresh token TTL |
| `OPENAI_API_KEY` | `""` | OpenAI API key (empty = heuristic mode) |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI-compatible endpoint |
| `LLM_MODEL` | `gpt-4o-mini` | Model name |
| `LLM_TEMPERATURE` | `0.4` | Generation temperature |
| `LLM_MAX_TOKENS` | `2048` | Max output tokens |
| `CORS_ORIGINS` | `["localhost:5173", "localhost:3000"]` | Allowed CORS origins |
| `FREE_TIER_DAILY_QUESTIONS` | `30` | Free tier question limit |
| `SUBSCRIPTION_MONTHLY_INR` | `299` | Monthly price (₹) |
| `SUBSCRIPTION_YEARLY_INR` | `2499` | Yearly price (₹) |

---

## Security Considerations

1. **Password hashing**: bcrypt via passlib (12 rounds default)
2. **JWT tokens**: HS256 signed, separate access/refresh types with expiry validation
3. **CORS**: Restricted to configured origins only
4. **Input validation**: Pydantic schemas with min/max length constraints
5. **SQL injection**: Prevented by SQLAlchemy ORM parameterized queries
6. **Foreign keys**: Enforced at DB level (PRAGMA foreign_keys = ON for SQLite)
7. **Rate limiting**: Not yet implemented (recommended for production)
8. **HTTPS**: Must be configured at reverse proxy level (nginx/Caddy)
