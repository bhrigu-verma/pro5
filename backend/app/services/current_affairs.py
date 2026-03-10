"""Current affairs pipeline – daily brief generation and syllabus linking."""

from datetime import date

from .llm import generate_mcqs


# In production, this would be replaced by a scraper + summarizer pipeline
# that runs at 06:00 IST via a scheduler (Celery/APScheduler/cron)

SAMPLE_NEWS_ITEMS = [
    {
        "source": "The Hindu",
        "title": "India's climate adaptation financing framework",
        "summary": (
            "India announced a new institutional framework for channeling climate adaptation "
            "finance to states and ULBs. The framework involves NABARD as the nodal agency "
            "and emphasizes convergence with existing schemes like MGNREGA and PMKSY. "
            "This addresses the adaptation-mitigation funding imbalance highlighted in the "
            "IPCC AR6 report. States will prepare District Adaptation Action Plans (DAAPs) "
            "aligned with NDC targets."
        ),
        "detailed_analysis": (
            "India's adaptation finance architecture has been fragmented across multiple ministries. "
            "The new framework creates a single-window mechanism through NABARD, which already "
            "manages the National Adaptation Fund. Key features: (1) District-level planning "
            "ensures local context, (2) Convergence with existing schemes reduces implementation "
            "costs, (3) Aligns with India's updated NDC commitments under Paris Agreement. "
            "For UPSC: This connects to GS3 Environment, GS2 Governance (federalism in climate "
            "action), and GS1 Geography (vulnerability mapping). Answer writing tip: Use this "
            "as an example when discussing climate governance or federal coordination."
        ),
        "syllabus_links": [
            "Mains GS3: Environment – Conservation, Environmental Impact Assessment",
            "Mains GS3: Disaster Management",
            "Mains GS2: Governance – Federalism, Centre-State Relations",
            "Prelims GS1: Environment",
        ],
        "tags": ["climate-change", "adaptation", "federalism", "nabard", "paris-agreement"],
    },
    {
        "source": "PIB",
        "title": "Cabinet approves Digital Public Infrastructure expansion",
        "summary": (
            "The Union Cabinet approved the next phase of India's DPI strategy, extending "
            "the India Stack architecture to healthcare (ABDM), education (ABC framework), "
            "and agriculture (AgriStack). The initiative builds on the success of UPI, "
            "Aadhaar, and DigiLocker. Budget allocation of ₹8,500 crore over 3 years. "
            "Open-source approach ensures interoperability and reduces vendor lock-in."
        ),
        "detailed_analysis": (
            "India's DPI model is increasingly being recognized globally (G20 presidency outcome). "
            "Key exam angles: (1) E-governance and digital inclusion, (2) Data privacy concerns "
            "under DPDP Act, (3) Comparison with Estonia's X-Road and Singapore's SingPass, "
            "(4) Impact on financial inclusion (Jan Dhan-Aadhaar-Mobile trinity). "
            "For UPSC Mains: Discuss how DPI reduces information asymmetry and transaction costs "
            "in governance. Ethical dimension: balancing efficiency with privacy and consent."
        ),
        "syllabus_links": [
            "Mains GS2: Governance – E-governance",
            "Mains GS3: Science and Technology – IT and Computers",
            "Mains GS4: Ethics – Technology and Ethics",
            "Prelims GS1: Science and Technology",
        ],
        "tags": ["digital-india", "dpi", "upi", "aadhaar", "e-governance"],
    },
    {
        "source": "PRS Legislative Research",
        "title": "Standing Committee recommendations on healthcare regulation",
        "summary": (
            "The Parliamentary Standing Committee on Health submitted recommendations for "
            "strengthening clinical establishment regulation. Key proposals: mandatory "
            "accreditation for all hospitals within 5 years, standardized treatment protocols, "
            "price caps on common procedures, and a digital health record mandate aligned "
            "with ABDM. The committee noted that only 12 states have adopted the Clinical "
            "Establishments Act, 2010."
        ),
        "detailed_analysis": (
            "Healthcare regulation in India is complicated by it being a State List subject. "
            "The Clinical Establishments Act 2010 is a Central law requiring state adoption. "
            "Key angles: (1) Centre-State relations in health governance, (2) Right to Health "
            "vs affordability, (3) Comparison with NHSA and Ayushman Bharat, (4) Universal "
            "Health Coverage SDG target. For UPSC: Use this to discuss cooperative federalism "
            "in social sector, parliamentary oversight mechanisms, and health as a public good."
        ),
        "syllabus_links": [
            "Mains GS2: Social Justice – Health, Education",
            "Mains GS2: Governance – Parliament and State Legislatures",
            "Mains GS2: Polity – Centre-State Relations",
            "Prelims GS1: Current Events",
        ],
        "tags": ["healthcare", "regulation", "standing-committee", "federalism", "sdg"],
    },
]


def get_daily_brief(target_date: date | None = None) -> dict:
    """
    Generate the daily current affairs brief.

    In production, this pulls from the scraper DB.
    For MVP, returns curated sample items with AI-generated MCQs.
    """
    today = target_date or date.today()

    # Generate MCQs linked to today's current affairs
    ca_topics = [item["title"] for item in SAMPLE_NEWS_ITEMS]
    all_mcqs = []
    for topic in ca_topics[:3]:
        mcqs = generate_mcqs(f"Current Affairs: {topic}", "medium", 3, "Prelims GS1")
        for mcq in mcqs:
            all_mcqs.append({
                "question": mcq.get("question", ""),
                "options": [
                    {"key": k, "text": v}
                    for k, v in mcq.get("options", {"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}).items()
                ],
                "correct_key": mcq.get("correct_key", "A"),
                "explanation": mcq.get("explanation", ""),
                "difficulty": "medium",
                "topic": f"Current Affairs",
                "is_pyq": False,
                "pyq_year": None,
            })

    # Ensure we always have MCQs even if LLM fails
    if not all_mcqs:
        for i, item in enumerate(SAMPLE_NEWS_ITEMS):
            all_mcqs.append({
                "question": f"With reference to '{item['title']}', consider the following statements:\n1. This development relates to {item['tags'][0] if item['tags'] else 'governance'}\n2. The primary implementing agency is at the central level\nWhich of the above is/are correct?",
                "options": [
                    {"key": "A", "text": "1 only"},
                    {"key": "B", "text": "2 only"},
                    {"key": "C", "text": "Both 1 and 2"},
                    {"key": "D", "text": "Neither 1 nor 2"},
                ],
                "correct_key": "C",
                "explanation": f"Both statements are correct regarding {item['title']}.",
                "difficulty": "medium",
                "topic": "Current Affairs",
                "is_pyq": False,
                "pyq_year": None,
            })

    items = []
    for item in SAMPLE_NEWS_ITEMS:
        items.append({
            "id": hash(item["title"]) % 100000,
            "source": item["source"],
            "title": item["title"],
            "summary": item["summary"],
            "detailed_analysis": item["detailed_analysis"],
            "syllabus_links": item["syllabus_links"],
            "tags": item["tags"],
            "published_on": today,
        })

    return {
        "date": today,
        "items": items,
        "mcqs": all_mcqs[:10],
        "reading_time_minutes": 15,
    }
