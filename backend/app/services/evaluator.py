"""UPSC answer evaluation – heuristic scorer + LLM integration."""

import re


# UPSC Mains directive words and what they demand
DIRECTIVE_WORDS = {
    "discuss": "Present various perspectives and arrive at a balanced view",
    "examine": "Investigate in detail, look at various angles",
    "critically analyze": "Examine merits and demerits with evidence, give your judgment",
    "critically examine": "Investigate strengths and weaknesses with evidence",
    "comment": "Give your opinion supported by facts",
    "elucidate": "Make clear, explain in detail",
    "enumerate": "List key points systematically",
    "evaluate": "Assess the value/worth of something",
    "illustrate": "Explain using examples and diagrams",
    "justify": "Present arguments in favour of a position",
    "substantiate": "Support with evidence and examples",
}

# Keywords that indicate good UPSC answer quality
QUALITY_INDICATORS = {
    "structure": [
        "introduction", "conclusion", "however", "therefore", "moreover",
        "furthermore", "in conclusion", "to summarize", "on the other hand",
        "firstly", "secondly", "way forward",
    ],
    "examples": [
        "article", "report", "committee", "commission", "scheme", "mission",
        "data", "according to", "census", "survey", "niti aayog", "supreme court",
        "constitutional", "amendment", "act of", "policy", "sdg", "index",
    ],
    "analysis": [
        "impact", "implication", "consequence", "significance", "challenge",
        "opportunity", "reform", "recommendation", "suggest", "perspective",
        "dimension", "aspect", "framework",
    ],
}


def evaluate_answer_heuristic(
    question: str,
    answer: str,
    word_limit: int = 150,
) -> dict:
    """
    Heuristic-based evaluation of a UPSC Mains answer.
    Provides immediate feedback even without LLM.
    """
    words = [w for w in answer.split() if w.strip()]
    word_count = len(words)
    answer_lower = answer.lower()

    # 1. Relevance (check if question keywords appear in answer)
    question_words = set(re.findall(r'\b\w{4,}\b', question.lower()))
    answer_words = set(re.findall(r'\b\w{4,}\b', answer_lower))
    overlap = len(question_words & answer_words)
    relevance = min(9.0, max(2.0, (overlap / max(len(question_words), 1)) * 10))

    # 2. Structure
    structure_hits = sum(1 for kw in QUALITY_INDICATORS["structure"] if kw in answer_lower)
    structure = min(9.0, max(1.0, structure_hits * 1.5))

    # Bonus for clear paragraph breaks
    paragraphs = [p.strip() for p in answer.split("\n") if p.strip()]
    if len(paragraphs) >= 3:
        structure = min(9.0, structure + 1.0)

    # 3. Content depth
    content_depth = min(8.0, max(2.0, word_count / max(word_limit * 0.2, 1)))
    analysis_hits = sum(1 for kw in QUALITY_INDICATORS["analysis"] if kw in answer_lower)
    content_depth = min(9.0, content_depth + analysis_hits * 0.5)

    # 4. Examples
    example_hits = sum(1 for kw in QUALITY_INDICATORS["examples"] if kw in answer_lower)
    examples = min(9.0, max(1.0, example_hits * 1.8))

    # 5. Language (basic checks)
    avg_sentence_len = word_count / max(answer.count(".") + answer.count("?"), 1)
    language = 7.0  # baseline
    if avg_sentence_len > 35:
        language -= 1.5  # Sentences too long
    if avg_sentence_len < 8:
        language -= 1.0  # Too choppy

    # 6. Word limit adherence
    deviation = abs(word_count - word_limit)
    deviation_pct = deviation / max(word_limit, 1)
    word_limit_score = 9.0 if deviation_pct <= 0.07 else 7.0 if deviation_pct <= 0.2 else 4.0 if deviation_pct <= 0.4 else 2.0

    # Total
    scores = {
        "relevance": round(relevance, 1),
        "structure": round(structure, 1),
        "content_depth": round(content_depth, 1),
        "examples": round(examples, 1),
        "language": round(language, 1),
        "word_limit": round(word_limit_score, 1),
    }
    scores["total"] = round(sum(scores.values()) / 6, 1)

    # Generate feedback
    strengths = []
    improvements = []

    if structure >= 6:
        strengths.append("Good structural flow with logical connectors.")
    else:
        improvements.append("Use clear Introduction → Body (with headings) → Conclusion → Way Forward structure.")

    if examples >= 5:
        strengths.append("Effective use of examples and references.")
    else:
        improvements.append("Include at least 2-3 specific Indian examples: constitutional articles, committee reports, government schemes, or recent data.")

    if relevance >= 6:
        strengths.append("Answer addresses the question's core demand.")
    else:
        improvements.append("Re-read the question carefully. Identify the directive word and ensure every paragraph serves the question's demand.")

    if word_limit_score < 7:
        improvements.append(f"Target {word_limit} words (±10%). Your answer has {word_count} words.")

    if content_depth >= 6:
        strengths.append("Good analytical depth.")
    else:
        improvements.append("Go beyond description – analyze causes, impacts, and suggest reforms/way forward.")

    feedback = f"Overall score: {scores['total']}/10. "
    if scores["total"] >= 7:
        feedback += "Strong answer. Focus on refining examples and adding value-add points."
    elif scores["total"] >= 5:
        feedback += "Decent attempt. Improve structure and add more specific Indian examples."
    else:
        feedback += "Needs significant improvement. Focus on understanding the question demand and building structured responses."

    return {
        "scores": scores,
        "word_count": word_count,
        "feedback": feedback,
        "strengths": strengths,
        "improvements": improvements,
        "model_answer": "",
    }
