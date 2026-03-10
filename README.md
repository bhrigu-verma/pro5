# ParikshaMitra – AI UPSC Tutor

AI-powered personalised tutor for UPSC Civil Services aspirants, expandable to JEE, NEET, and CA exams.

## Features

| Feature | Description |
|---------|-------------|
| **Adaptive Study Plans** | Phase-based (Foundation → Integration → Prelims → Mains → Revision) plans generated from your target date, daily hours, and weak areas |
| **AI Teaching Engine** | Topic explanations at beginner / intermediate / exam-ready levels in English, Hindi, or Hinglish |
| **MCQ Quiz Engine** | UPSC-caliber MCQs with PYQ bank, AI generation, and score tracking |
| **Answer Evaluation** | 6-dimension rubric scoring (relevance, structure, depth, examples, language, word limit) with AI feedback |
| **Current Affairs** | Daily 15-min briefs from The Hindu / PIB / PRS with syllabus linking and practice MCQs |
| **Spaced Repetition** | SM-2 algorithm adapted for UPSC revision schedules |
| **Analytics Dashboard** | Readiness score, weak/strong topics, streaks, topic-wise progress, answer trends |
| **Auth & Onboarding** | JWT auth, 3-step personalised onboarding flow |

## Tech Stack

- **Backend**: Python 3.11 + FastAPI + SQLAlchemy 2 + Pydantic v2
- **Frontend**: React 18 + TypeScript + Tailwind CSS + Vite
- **AI/LLM**: OpenAI SDK (GPT-4o-mini default, swappable)
- **Auth**: JWT (python-jose) + bcrypt
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Deployment**: Docker Compose

## Project Structure

```
├── backend/app/
│   ├── main.py              # FastAPI entry – mounts all routers
│   ├── config.py             # Pydantic-settings (env vars / .env)
│   ├── db.py                 # SQLAlchemy engine & session
│   ├── models.py             # 8 ORM models
│   ├── schemas.py            # ~25 Pydantic request/response models
│   ├── seed.py               # UPSC syllabus seeder (41 topics)
│   ├── routers/              # 9 API router modules
│   │   ├── auth.py           # Register, login, refresh, profile, onboarding
│   │   ├── syllabus.py       # Syllabus tree, topic list, search
│   │   ├── plans.py          # Study plan generation & daily tasks
│   │   ├── teach.py          # AI topic explanations
│   │   ├── quiz.py           # MCQ generation & submission
│   │   ├── current_affairs.py # Daily current affairs brief
│   │   ├── answers.py        # Answer evaluation (AI + heuristic)
│   │   ├── revision.py       # Spaced repetition card CRUD
│   │   └── analytics.py      # Performance analytics
│   └── services/             # Business logic layer
│       ├── auth.py           # JWT + password hashing
│       ├── deps.py           # FastAPI auth dependency
│       ├── llm.py            # OpenAI wrapper (explain, MCQ, eval, CA)
│       ├── planner.py        # 5-phase study plan generator
│       ├── evaluator.py      # Heuristic answer scorer
│       ├── mcq.py            # Question bank + PYQ samples
│       ├── current_affairs.py # Daily brief + syllabus linking
│       └── spaced_repetition.py # SM-2 algorithm
├── frontend/src/
│   ├── App.tsx               # Route definitions
│   ├── context/AuthContext.tsx # JWT auth state management
│   ├── lib/api.ts            # Axios with auto-refresh interceptor
│   ├── components/Layout.tsx  # Sidebar + responsive shell
│   └── pages/                # 10 page components
│       ├── LoginPage.tsx, RegisterPage.tsx, OnboardingPage.tsx
│       ├── DashboardPage.tsx, SyllabusPage.tsx, TeachPage.tsx
│       ├── QuizPage.tsx, CurrentAffairsPage.tsx
│       ├── AnswerWritingPage.tsx, RevisionPage.tsx
│       ├── AnalyticsPage.tsx, StudyPlanPage.tsx
├── tests/test_api.py         # 20+ API integration tests
├── docs/                     # Product blueprint, architecture, schema, deployment
├── Dockerfile & docker-compose.yml
└── requirements.txt
```

## Quick Start

### Backend

```bash
cd /path/to/pro5
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional: set OpenAI API key for AI features
echo 'OPENAI_API_KEY=sk-your-key' > .env

uvicorn backend.app.main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Frontend

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173

### Tests

```bash
pytest tests/ -v
```

### Docker

```bash
docker compose up --build
```

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | No | Create account |
| POST | `/auth/login` | No | Get JWT tokens |
| POST | `/auth/refresh` | No | Refresh access token |
| GET | `/auth/me` | Yes | Get profile |
| PUT | `/auth/onboard` | Yes | Complete onboarding |
| GET | `/syllabus/tree` | No | Full syllabus tree |
| GET | `/syllabus/topics` | No | Filtered topic list |
| GET | `/syllabus/search?q=` | No | Search topics |
| POST | `/plans/generate` | Yes | Generate study plan |
| GET | `/plans/active` | Yes | Get active plan |
| GET | `/plans/tasks` | Yes | Today's tasks |
| PATCH | `/plans/tasks/{id}/complete` | Yes | Mark task done |
| POST | `/teach/explain` | Yes | AI topic explanation |
| POST | `/quiz/generate` | Yes | Generate MCQ quiz |
| POST | `/quiz/submit` | Yes | Submit quiz answers |
| GET | `/current-affairs/daily` | Yes | Daily CA brief |
| POST | `/answers/evaluate` | Yes | Evaluate answer |
| GET | `/answers/history` | Yes | Past evaluations |
| GET | `/revision/due` | Yes | Due revision cards |
| POST | `/revision/cards` | Yes | Create card |
| POST | `/revision/review` | Yes | Review card (SM-2) |
| GET | `/revision/stats` | Yes | Revision stats |
| GET | `/analytics/summary` | Yes | Performance overview |
| GET | `/analytics/topic-progress` | Yes | Per-topic breakdown |
| GET | `/analytics/answer-trends` | Yes | Answer score trends |

## Configuration

All settings via environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./pariksha_mitra.db` | Database connection |
| `SECRET_KEY` | `CHANGE-ME-…` | JWT signing key |
| `OPENAI_API_KEY` | *(empty)* | OpenAI key for AI features |
| `LLM_MODEL` | `gpt-4o-mini` | LLM model name |
| `CORS_ORIGINS` | `localhost:5173,3000` | Allowed CORS origins |

## Syllabus Note

Syllabus data is anchored to official UPSC exam pages. For production, ingest the exact notification appendix text and version by year.
