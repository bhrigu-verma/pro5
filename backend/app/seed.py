from sqlalchemy.orm import Session

from .models import SyllabusTopic

UPSCSOURCE_PRELIMS_2026 = "https://upsc.gov.in/examinations/Civil%20Services%20%28Preliminary%29%20Examination%2C%202026"
UPSCSOURCE_MAINS_2024 = "https://upsc.gov.in/examinations/Civil%20Services%20%28Main%29%20Examination%2C%202024"


SYLLABUS_ROWS = [
    {"stage": "Prelims", "paper": "GS1", "topic": "Current events", "subtopic": "National and international importance"},
    {"stage": "Prelims", "paper": "GS1", "topic": "History", "subtopic": "History of India and Indian National Movement"},
    {"stage": "Prelims", "paper": "GS1", "topic": "Geography", "subtopic": "Indian and World Geography - Physical, Social, Economic"},
    {"stage": "Prelims", "paper": "GS1", "topic": "Polity", "subtopic": "Indian Polity and Governance - Constitution, Political System, Panchayati Raj, Public Policy, Rights Issues"},
    {"stage": "Prelims", "paper": "GS1", "topic": "Economy", "subtopic": "Economic and Social Development - Sustainable Development, Poverty, Inclusion, Demographics, Social Sector initiatives"},
    {"stage": "Prelims", "paper": "GS1", "topic": "Environment", "subtopic": "General issues on Environmental ecology, Biodiversity and Climate Change"},
    {"stage": "Prelims", "paper": "GS1", "topic": "Science", "subtopic": "General Science"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Comprehension", "subtopic": "Reading comprehension"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Interpersonal skills", "subtopic": "Communication skills"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Logical reasoning", "subtopic": "Analytical ability"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Decision making", "subtopic": "Problem solving"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "General mental ability", "subtopic": "Quant and reasoning basics"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Numeracy", "subtopic": "Class X level numbers, relations, orders of magnitude"},
    {"stage": "Prelims", "paper": "GS2-CSAT", "topic": "Data interpretation", "subtopic": "Class X level charts, graphs, tables, sufficiency"},
    {"stage": "Mains", "paper": "Essay", "topic": "Essay", "subtopic": "Multiple essays on given topics"},
    {"stage": "Mains", "paper": "GS1", "topic": "Indian Heritage and Culture", "subtopic": "Art forms, literature, architecture"},
    {"stage": "Mains", "paper": "GS1", "topic": "Modern Indian History", "subtopic": "Mid-18th century onwards, freedom struggle"},
    {"stage": "Mains", "paper": "GS1", "topic": "Post-independence", "subtopic": "Consolidation and reorganization"},
    {"stage": "Mains", "paper": "GS1", "topic": "World History", "subtopic": "18th century events, industrial revolution, world wars, redrawal of boundaries"},
    {"stage": "Mains", "paper": "GS1", "topic": "Indian Society", "subtopic": "Diversity, women, population, poverty, urbanization, globalization"},
    {"stage": "Mains", "paper": "GS1", "topic": "Geography", "subtopic": "Physical geography, natural resources, industries, geophysical phenomena"},
    {"stage": "Mains", "paper": "GS2", "topic": "Constitution and Polity", "subtopic": "Features, amendments, functions and responsibilities of Union and States"},
    {"stage": "Mains", "paper": "GS2", "topic": "Governance", "subtopic": "Parliament, judiciary, ministries, pressure groups, SHGs, NGOs"},
    {"stage": "Mains", "paper": "GS2", "topic": "Welfare and Social Justice", "subtopic": "Policies, vulnerable sections, mechanisms, health and education"},
    {"stage": "Mains", "paper": "GS2", "topic": "International Relations", "subtopic": "India and neighbours, bilateral/groupings, global institutions"},
    {"stage": "Mains", "paper": "GS3", "topic": "Indian Economy", "subtopic": "Planning, growth, inclusive development, budgeting, mobilization of resources"},
    {"stage": "Mains", "paper": "GS3", "topic": "Agriculture and Food", "subtopic": "Cropping patterns, irrigation, storage, PDS, technology"},
    {"stage": "Mains", "paper": "GS3", "topic": "Science and Tech", "subtopic": "Developments, indigenization, awareness"},
    {"stage": "Mains", "paper": "GS3", "topic": "Environment", "subtopic": "Conservation, pollution, EIA, climate change"},
    {"stage": "Mains", "paper": "GS3", "topic": "Security", "subtopic": "Internal security, terrorism, cyber security, border management"},
    {"stage": "Mains", "paper": "GS3", "topic": "Disaster Management", "subtopic": "Preparedness and response"},
    {"stage": "Mains", "paper": "GS4", "topic": "Ethics and Human Interface", "subtopic": "Essence, determinants, consequences in administration"},
    {"stage": "Mains", "paper": "GS4", "topic": "Attitude", "subtopic": "Content, structure, function; influence and persuasion"},
    {"stage": "Mains", "paper": "GS4", "topic": "Aptitude and Values", "subtopic": "Integrity, impartiality, non-partisanship, empathy"},
    {"stage": "Mains", "paper": "GS4", "topic": "Emotional Intelligence", "subtopic": "Concepts and utility"},
    {"stage": "Mains", "paper": "GS4", "topic": "Moral Thinkers", "subtopic": "Contributions of thinkers and philosophers"},
    {"stage": "Mains", "paper": "GS4", "topic": "Public Service Values", "subtopic": "Civil service values and ethics in public administration"},
    {"stage": "Mains", "paper": "GS4", "topic": "Probity in Governance", "subtopic": "Accountability, transparency, codes of ethics, RTI"},
    {"stage": "Mains", "paper": "GS4", "topic": "Case Studies", "subtopic": "Ethics case studies"},
    {"stage": "Mains", "paper": "Optional", "topic": "Optional Subject Paper I", "subtopic": "Subject-specific as per official list"},
    {"stage": "Mains", "paper": "Optional", "topic": "Optional Subject Paper II", "subtopic": "Subject-specific as per official list"},
]


OPTIONAL_SUBJECTS = [
    "Agriculture",
    "Animal Husbandry and Veterinary Science",
    "Anthropology",
    "Botany",
    "Chemistry",
    "Civil Engineering",
    "Commerce and Accountancy",
    "Economics",
    "Electrical Engineering",
    "Geography",
    "Geology",
    "History",
    "Law",
    "Management",
    "Mathematics",
    "Mechanical Engineering",
    "Medical Science",
    "Philosophy",
    "Physics",
    "Political Science and International Relations",
    "Psychology",
    "Public Administration",
    "Sociology",
    "Statistics",
    "Zoology",
    "Literature of one of the listed languages",
]


def seed_syllabus_if_empty(db: Session) -> None:
    exists = db.query(SyllabusTopic).first()
    if exists:
        return

    for row in SYLLABUS_ROWS:
        src = UPSCSOURCE_PRELIMS_2026 if row["stage"] == "Prelims" else UPSCSOURCE_MAINS_2024
        db.add(
            SyllabusTopic(
                exam_track="UPSC_CSE",
                stage=row["stage"],
                paper=row["paper"],
                topic=row["topic"],
                subtopic=row["subtopic"],
                source_url=src,
                source_note="Mapped from UPSC official CSE notification syllabus sections; verify yearly notification updates.",
            )
        )

    for subject in OPTIONAL_SUBJECTS:
        db.add(
            SyllabusTopic(
                exam_track="UPSC_CSE",
                stage="Mains",
                paper="Optional",
                topic=subject,
                subtopic="Paper I and Paper II as per official syllabus",
                source_url=UPSCSOURCE_MAINS_2024,
                source_note="Optional subject list from official UPSC CSE framework.",
            )
        )

    db.commit()
