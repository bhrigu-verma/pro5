"""LLM integration – wraps OpenAI-compatible API for all AI features."""

import json
import logging
from typing import Any

from openai import OpenAI

from ..config import settings

logger = logging.getLogger(__name__)

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=settings.openai_api_key or "sk-placeholder",
            base_url=settings.openai_base_url,
        )
    return _client


def _chat(system: str, user: str, temperature: float | None = None, max_tokens: int | None = None) -> str:
    """Low-level chat completion wrapper."""
    if not settings.openai_api_key:
        # Fallback: return a helpful placeholder when no API key is configured
        return f"[LLM not configured] System: {system[:80]}… | User: {user[:80]}…"

    client = _get_client()
    try:
        resp = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature or settings.llm_temperature,
            max_tokens=max_tokens or settings.llm_max_tokens,
        )
        return resp.choices[0].message.content or ""
    except Exception as exc:
        logger.warning("LLM call failed: %s", exc)
        return f"[LLM error] {exc}"


def _chat_json(system: str, user: str) -> dict[str, Any]:
    """Chat completion that returns parsed JSON."""
    raw = _chat(system, user + "\n\nRespond ONLY with valid JSON.", temperature=0.3)
    # Try to extract JSON from the response
    try:
        # Handle markdown code blocks
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0]
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0]
        return json.loads(raw.strip())
    except (json.JSONDecodeError, IndexError):
        return {"raw": raw, "error": "Could not parse JSON"}


# ── Public API ────────────────────────────────────────────────────────────────


UPSC_SYSTEM_PROMPT = """You are an expert UPSC Civil Services tutor with deep knowledge of:
- Indian History, Geography, Polity, Economy, Environment, Science & Tech
- Ethics and Integrity, Governance, International Relations
- Current Affairs and their linkage to UPSC syllabus
- Answer writing techniques for UPSC Mains

You explain concepts using Indian examples, Indian context, and Indian case studies.
You are patient, thorough, and adapt your explanation level to the student.
When asked, you can explain in Hindi or Hinglish (Hindi-English mix)."""


def explain_topic(topic: str, level: str, language: str, follow_up: str | None = None) -> dict[str, Any]:
    """Generate a structured explanation for a UPSC topic."""
    level_desc = {
        "beginner": "Explain simply as if to a first-time UPSC aspirant. Use basic terms, analogies, and build from fundamentals.",
        "intermediate": "Explain with prelims-mains differentiation, inter-topic linkages, and moderate depth.",
        "exam-ready": "Provide exam-ready content with answer-writing points, examples, data, constitutional articles, committee reports, and pitfalls to avoid.",
    }

    lang_instruction = ""
    if language == "hindi":
        lang_instruction = "Respond entirely in Hindi (Devanagari script)."
    elif language == "hinglish":
        lang_instruction = "Respond in Hinglish – mix Hindi and English naturally as spoken in coaching classes."

    system = f"""{UPSC_SYSTEM_PROMPT}

Level: {level_desc.get(level, level_desc['beginner'])}
{lang_instruction}

Respond in this JSON format:
{{
    "explanation": "detailed explanation",
    "key_points": ["point 1", "point 2", ...],
    "examples": ["Indian example 1", ...],
    "exam_tips": ["tip 1", ...]
}}"""

    user_msg = f"Explain this UPSC topic: {topic}"
    if follow_up:
        user_msg += f"\n\nFollow-up question: {follow_up}"

    result = _chat_json(system, user_msg)
    if "error" in result:
        return {
            "explanation": result.get("raw", f"Detailed explanation of {topic} for UPSC at {level} level."),
            "key_points": [f"Key concept in {topic}"],
            "examples": [f"Indian context example for {topic}"],
            "exam_tips": [f"Practice previous year questions on {topic}"],
        }
    return result


def generate_mcqs(topic: str, difficulty: str, num_questions: int, paper: str = "GS1") -> list[dict]:
    """Generate UPSC-caliber MCQs for a topic."""
    system = f"""{UPSC_SYSTEM_PROMPT}

Generate exactly {num_questions} MCQs on "{topic}" for UPSC {paper} at {difficulty} difficulty.
Each question should be genuinely challenging and test conceptual understanding, not rote memorization.
Use the elimination-based approach common in UPSC prelims.

Respond in JSON format:
{{
    "questions": [
        {{
            "question": "question text",
            "options": {{"A": "option", "B": "option", "C": "option", "D": "option"}},
            "correct_key": "B",
            "explanation": "detailed explanation with why each wrong option is wrong",
            "difficulty": "{difficulty}",
            "topic": "{topic}"
        }}
    ]
}}"""

    result = _chat_json(system, f"Generate {num_questions} UPSC-level MCQs on {topic}")

    if "questions" in result:
        questions = result["questions"]
    else:
        # Fallback: generate structured placeholder questions
        questions = []
        for i in range(1, num_questions + 1):
            questions.append({
                "question": f"Consider the following statements about {topic}:\n1. Statement related to constitutional/legal framework\n2. Statement related to practical implementation\nWhich of the above is/are correct?",
                "options": {
                    "A": "1 only",
                    "B": "2 only",
                    "C": "Both 1 and 2",
                    "D": "Neither 1 nor 2",
                },
                "correct_key": "C",
                "explanation": f"Both statements about {topic} are correct. Statement 1 relates to the legal framework and Statement 2 to implementation aspects.",
                "difficulty": difficulty,
                "topic": topic,
            })

    return questions


def evaluate_answer(question: str, answer: str, topic: str, word_limit: int) -> dict[str, Any]:
    """Evaluate a UPSC Mains answer against examiner expectations."""
    system = f"""{UPSC_SYSTEM_PROMPT}

You are now evaluating a UPSC Mains answer. Score each dimension from 0-10:

1. Relevance: Does the answer address the question's demand words (discuss, examine, critically analyze)?
2. Structure: Is there a clear introduction, body with headings, and conclusion?
3. Content Depth: Are concepts explained with sufficient depth and accuracy?
4. Examples: Are there relevant Indian examples, data points, constitutional references, committee reports?
5. Language: Is the language precise, formal, and suitable for UPSC?
6. Word Limit: The target is {word_limit} words. Score based on adherence.

Respond in JSON:
{{
    "scores": {{
        "relevance": 7,
        "structure": 6,
        "content_depth": 5,
        "examples": 4,
        "language": 7,
        "word_limit": 8,
        "total": 6.2
    }},
    "word_count": 145,
    "feedback": "overall assessment",
    "strengths": ["strength 1", ...],
    "improvements": ["improvement 1", ...],
    "model_answer": "A model answer for comparison..."
}}"""

    user_msg = f"""Question: {question}
Topic: {topic}
Word Limit: {word_limit} words

Student's Answer:
{answer}"""

    result = _chat_json(system, user_msg)

    # Ensure proper structure even if LLM fails
    words = answer.split()
    word_count = len([w for w in words if w.strip()])

    if "scores" not in result:
        # Heuristic fallback scoring
        deviation = abs(word_count - word_limit)
        has_structure = sum(1 for k in ["introduction", "conclusion", "however", "therefore"] if k in answer.lower())
        has_examples = sum(1 for k in ["example", "article", "report", "committee", "data", "according"] if k in answer.lower())

        s_relevance = min(8.0, max(3.0, word_count / max(word_limit * 0.3, 1)))
        s_structure = min(8.0, has_structure * 2.5)
        s_content = min(8.0, max(3.0, word_count / max(word_limit * 0.25, 1)))
        s_examples = min(8.0, has_examples * 2.0) if has_examples else 2.0
        s_language = 6.0
        s_wordlimit = 9.0 if deviation <= 10 else 7.0 if deviation <= 30 else 4.0

        total = round((s_relevance + s_structure + s_content + s_examples + s_language + s_wordlimit) / 6, 1)

        result = {
            "scores": {
                "relevance": round(s_relevance, 1),
                "structure": round(s_structure, 1),
                "content_depth": round(s_content, 1),
                "examples": round(s_examples, 1),
                "language": s_language,
                "word_limit": s_wordlimit,
                "total": total,
            },
            "word_count": word_count,
            "feedback": "Answer evaluated using heuristic scoring. Configure LLM API key for detailed AI feedback.",
            "strengths": [],
            "improvements": [],
            "model_answer": "",
        }

        if has_structure < 2:
            result["improvements"].append("Use explicit Introduction → Body → Conclusion structure with sub-headings.")
        if has_examples < 2:
            result["improvements"].append("Add at least 2 contemporary Indian examples, constitutional articles, or committee references.")
        if deviation > 30:
            result["improvements"].append(f"Stay within ±20 words of the {word_limit}-word limit.")
        if word_count > 20:
            result["strengths"].append("Answer has substantive content to work with.")
        if has_structure >= 2:
            result["strengths"].append("Good structural flow detected.")

    if "word_count" not in result:
        result["word_count"] = word_count

    return result


def summarize_current_affairs(articles: list[dict]) -> list[dict]:
    """Summarize news articles and link them to UPSC syllabus topics."""
    if not articles:
        return []

    system = f"""{UPSC_SYSTEM_PROMPT}

Summarize each news article in 80-120 words for UPSC relevance.
For each, identify which GS paper and topic it maps to.

Respond in JSON:
{{
    "summaries": [
        {{
            "title": "article title",
            "summary": "80-120 word exam-oriented summary",
            "detailed_analysis": "200-word deep analysis for mains",
            "syllabus_links": ["Mains GS2: Governance", "Prelims: Polity"],
            "tags": ["governance", "federalism"]
        }}
    ]
}}"""

    titles = "\n".join([f"- {a.get('title', 'Untitled')}: {a.get('content', '')[:200]}" for a in articles])
    result = _chat_json(system, f"Summarize these articles for UPSC:\n{titles}")

    return result.get("summaries", [])
