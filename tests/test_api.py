"""ParikshaMitra API test suite."""

import os
import pytest
from fastapi.testclient import TestClient

# Use a temp test database
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_pariksha.db")

from backend.app.main import app, init_db

# Ensure tables exist before any test runs
init_db()

client = TestClient(app)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _register_user(
    email: str = "test@example.com",
    password: str = "TestPass123",
    full_name: str = "Test User",
) -> dict:
    """Register a user and return the token response."""
    resp = client.post("/auth/register", json={
        "full_name": full_name,
        "email": email,
        "password": password,
    })
    return resp


def _auth_header(email: str = "test@example.com", password: str = "TestPass123") -> dict:
    """Get auth headers (register if needed, then login)."""
    # Try login first
    resp = client.post("/auth/login", json={"email": email, "password": password})
    if resp.status_code != 200:
        resp = _register_user(email=email, password=password)
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ── Health ────────────────────────────────────────────────────────────────────

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "ParikshaMitra" in response.json()["app"]


# ── Auth ──────────────────────────────────────────────────────────────────────

def test_register():
    resp = _register_user(email="reg@test.com")
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_register_duplicate():
    _register_user(email="dup@test.com")
    resp = _register_user(email="dup@test.com")
    assert resp.status_code == 409


def test_login():
    _register_user(email="login@test.com")
    resp = client.post("/auth/login", json={"email": "login@test.com", "password": "TestPass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password():
    _register_user(email="wrongpw@test.com")
    resp = client.post("/auth/login", json={"email": "wrongpw@test.com", "password": "WrongPass"})
    assert resp.status_code == 401


def test_get_profile():
    headers = _auth_header(email="profile@test.com")
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "profile@test.com"


def test_onboarding():
    headers = _auth_header(email="onboard@test.com")
    resp = client.put("/auth/onboard", headers=headers, json={
        "exam_track": "UPSC_CSE",
        "target_exam_date": "2026-06-01",
        "daily_hours": 6,
        "level": "beginner",
        "weak_areas": {"Polity": 0.8, "Economy": 0.9},
    })
    assert resp.status_code == 200
    assert resp.json()["onboarding_complete"] is True


def test_token_refresh():
    resp = _register_user(email="refresh@test.com")
    refresh = resp.json()["refresh_token"]
    resp2 = client.post("/auth/refresh", json={"refresh_token": refresh})
    assert resp2.status_code == 200
    assert "access_token" in resp2.json()


# ── Syllabus ──────────────────────────────────────────────────────────────────

def test_syllabus_tree():
    response = client.get("/syllabus/tree")
    assert response.status_code == 200
    body = response.json()
    assert "Prelims" in body
    assert "Mains" in body


def test_syllabus_topics():
    resp = client.get("/syllabus/topics?exam_track=UPSC_CSE&stage=Prelims")
    assert resp.status_code == 200
    assert len(resp.json()) > 0


def test_syllabus_search():
    resp = client.get("/syllabus/search?q=polity")
    assert resp.status_code == 200


# ── Teaching Engine ───────────────────────────────────────────────────────────

def test_explain_topic():
    headers = _auth_header(email="teach@test.com")
    resp = client.post("/teach/explain", headers=headers, json={
        "topic": "Fundamental Rights",
        "level": "beginner",
        "language": "english",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["topic"] == "Fundamental Rights"
    assert "explanation" in data


# ── Quiz ──────────────────────────────────────────────────────────────────────

def test_quiz_generate():
    headers = _auth_header(email="quiz@test.com")
    resp = client.post("/quiz/generate", headers=headers, json={
        "topic": "Indian Polity",
        "difficulty": "medium",
        "num_questions": 3,
    })
    assert resp.status_code == 200
    questions = resp.json()
    assert len(questions) >= 1  # at least some questions generated


def test_quiz_submit():
    headers = _auth_header(email="quizsub@test.com")
    resp = client.post("/quiz/submit", headers=headers, json={
        "topic": "Indian Polity",
        "paper": "GS1",
        "difficulty": "medium",
        "answers": [
            {"question_id": 1, "selected": "A", "correct": "A", "concept": "Polity"},
            {"question_id": 2, "selected": "B", "correct": "C", "concept": "Economy"},
        ],
        "time_taken_seconds": 120,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert data["correct"] == 1


# ── Current Affairs ───────────────────────────────────────────────────────────

def test_current_affairs_daily():
    headers = _auth_header(email="ca@test.com")
    resp = client.get("/current-affairs/daily", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "mcqs" in data


# ── Answer Evaluation ────────────────────────────────────────────────────────

def test_answer_evaluate():
    headers = _auth_header(email="eval@test.com")
    resp = client.post("/answers/evaluate", headers=headers, json={
        "question_text": "Discuss the significance of Fundamental Rights in the Indian Constitution.",
        "topic": "Polity",
        "paper": "GS2",
        "answer_text": (
            "Fundamental Rights enshrined in Part III of the Indian Constitution are essential for "
            "democratic governance. They protect individual liberty against state action. Article 14 "
            "guarantees equality before law. Article 19 provides six freedoms including speech and "
            "expression. Article 21 protects life and personal liberty. The Supreme Court has expanded "
            "Article 21 to include right to education, health, and clean environment. However, these "
            "rights are not absolute and can be restricted on grounds of sovereignty, public order, "
            "and morality. The balance between rights and restrictions is a hallmark of Indian democracy. "
            "Recent challenges include data privacy, hate speech regulation, and balancing security with liberty."
        ),
        "word_limit": 150,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "scores" in data
    assert data["scores"]["total"] > 0


def test_answer_too_short():
    headers = _auth_header(email="short@test.com")
    resp = client.post("/answers/evaluate", headers=headers, json={
        "question_text": "Discuss federalism.",
        "topic": "Polity",
        "answer_text": "I don't know.",
        "word_limit": 150,
    })
    assert resp.status_code == 400


# ── Revision Cards ────────────────────────────────────────────────────────────

def test_create_revision_card():
    headers = _auth_header(email="rev@test.com")
    resp = client.post("/revision/cards", headers=headers, json={
        "front": "What is Article 370?",
        "back": "Special status provision for J&K, abrogated in 2019.",
        "topic": "Polity",
        "card_type": "concept",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["front"] == "What is Article 370?"
    assert data["id"] > 0


def test_get_due_cards():
    headers = _auth_header(email="rev2@test.com")
    # Create a card first
    client.post("/revision/cards", headers=headers, json={
        "front": "What is GST?",
        "back": "Goods and Services Tax – indirect tax reform.",
        "topic": "Economy",
    })
    resp = client.get("/revision/due", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_review_card():
    headers = _auth_header(email="rev3@test.com")
    create_resp = client.post("/revision/cards", headers=headers, json={
        "front": "DPSP?",
        "back": "Directive Principles of State Policy – Part IV",
        "topic": "Polity",
    })
    card_id = create_resp.json()["id"]
    resp = client.post("/revision/review", headers=headers, json={
        "card_id": card_id,
        "quality": 4,
    })
    assert resp.status_code == 200
    assert resp.json()["interval_days"] >= 1


def test_revision_stats():
    headers = _auth_header(email="revstats@test.com")
    resp = client.get("/revision/stats", headers=headers)
    assert resp.status_code == 200
    assert "total_cards" in resp.json()


# ── Analytics ─────────────────────────────────────────────────────────────────

def test_analytics_summary():
    headers = _auth_header(email="analytics@test.com")
    resp = client.get("/analytics/summary", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "readiness" in data
    assert "cards_due_today" in data


# ── Study Plans ───────────────────────────────────────────────────────────────

def test_generate_study_plan():
    headers = _auth_header(email="plan@test.com")
    # Must onboard first
    client.put("/auth/onboard", headers=headers, json={
        "exam_track": "UPSC_CSE",
        "target_exam_date": "2026-06-01",
        "daily_hours": 6,
        "level": "beginner",
        "weak_areas": {"Polity": 0.8},
    })
    resp = client.post("/plans/generate", headers=headers, json={
        "target_date": "2026-06-01",
        "daily_hours": 6,
        "weak_areas": {"Polity": 0.8},
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_active"] is True
    assert "tasks_preview" in data


def test_get_active_plan():
    headers = _auth_header(email="plan@test.com")
    resp = client.get("/plans/active", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["is_active"] is True


def test_get_daily_tasks():
    headers = _auth_header(email="plan@test.com")
    resp = client.get("/plans/tasks", headers=headers)
    assert resp.status_code == 200
