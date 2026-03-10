# AI Personalised Tutor for UPSC (Expandable to JEE/NEET/CA)

## 1) UPSC preparation journey (Day 1 to exam day)

### Phase A: Orientation (Week 1-2)
- Understand exam structure: Prelims (GS1 + CSAT), Mains (Essay, GS1-4, Optional, language papers), Interview.
- Baseline test for GS static + CSAT aptitude.
- Set target year and attempt strategy.

### Phase B: Foundation (Month 1-4)
- NCERT + core standard books + basic current affairs.
- Build subject-wise concept maps and first revision cycle.
- Start light answer writing (2-3 answers/day).

### Phase C: Integration (Month 5-8)
- Static + current affairs integration by syllabus topic.
- Prelims MCQ drills + Mains answer-writing every week.
- Weak-area intervention from analytics.

### Phase D: Prelims-intensive (3-4 months before prelims)
- Daily MCQ blocks + elimination techniques.
- Full-length mock analysis, not just score tracking.
- CSAT practice for risk mitigation.

### Phase E: Mains-intensive (after prelims)
- Daily answer writing and sectional tests.
- Ethics case studies, Essay drills, Optional depth.
- Value addition: data points, constitutional articles, examples.

### Phase F: Interview (post mains result)
- DAF-based profiling, issue-based discussions.
- Mock interviews with personality feedback.

### Common struggles
- Syllabus diffusion and lack of prioritization.
- Current affairs overload (3+ hours/day inefficiency).
- Inconsistent revision (forgetting curve).
- Lack of actionable feedback on answers.
- Coaching dependency without personalization.

## 2) Great tutor vs bad coaching, and AI replication

### Great tutor traits
- Diagnoses specific gaps quickly.
- Explains same concept at different levels.
- Gives precise, non-generic feedback.
- Tracks progress longitudinally and adapts plan.
- Keeps motivation and accountability high.

### Bad coaching traits
- One-size-fits-all pace.
- Content dump without retention system.
- Mock marks without diagnosis.
- No individual feedback loop.

### AI replication pattern
- Adaptive planner: plan updates daily from lag + performance.
- Teaching engine: beginner/intermediate/exam-ready explanations.
- Granular evaluator: rubric-based feedback on structure/content/examples.
- Revision intelligence: spaced repetition scheduler tied to performance.
- Mentor tone: nudges, deadlines, and weekly reflection.

## 3) UPSC syllabus mapping (official foundation)

> Foundation references are official UPSC exam pages in `backend/app/data/upsc_sources.md`.

### Prelims GS Paper I (official headings)
- Current events of national and international importance
- History of India and Indian National Movement
- Indian and World Geography
- Indian Polity and Governance
- Economic and Social Development
- Environmental ecology, Biodiversity, Climate Change
- General Science

### Prelims GS Paper II (CSAT)
- Comprehension
- Interpersonal skills including communication skills
- Logical reasoning and analytical ability
- Decision making and problem solving
- General mental ability
- Basic numeracy (Class X level)
- Data interpretation (Class X level)

### Mains GS Paper I
- Indian culture (art forms, literature, architecture)
- Modern Indian history, freedom struggle
- Post-independence consolidation
- World history (18th century onwards)
- Indian society (diversity, women, poverty, urbanization, globalization)
- Geography of world and India, geophysical phenomena

### Mains GS Paper II
- Constitution, polity, governance, social justice, international relations
- Parliament, judiciary, executive, federalism, pressure groups
- Welfare schemes and vulnerable sections
- India-neighbourhood and global institutions

### Mains GS Paper III
- Economy, planning, growth, budgeting, inclusive development
- Agriculture, food processing, storage, PDS, technology missions
- Science and technology
- Environment, conservation, climate, disaster management
- Internal security, cyber, organized crime, border management

### Mains GS Paper IV (Ethics)
- Ethics and human interface
- Attitude and aptitude
- Emotional intelligence
- Thinkers and philosophers
- Public service values and probity
- Case studies on ethics in governance

### Essay
- Multi-domain essays with coherence, balance, and depth.

### Optional subject
- One optional subject, two papers (Paper I and II) from UPSC list.
- Optional list modeled in DB seed for planning.

## 4) Spaced repetition for UPSC

### Why it works
- Human memory decays non-linearly; retrieval at increasing intervals improves retention.

### Implementation approach
- Unit of revision: topic fact card / concept card / current-affair linkage card.
- Scheduler: SM-2 style updates by response quality (0-5).
- Revision buckets: D+1, D+3, D+7, D+15, D+30, D+60.
- Link to user performance: low quiz accuracy shortens interval.

### UPSC-specific usage
- Current affairs: convert daily brief into cards tagged to GS papers.
- Static GS: article-based and concept-based cards.
- Mains value-add: examples, committee reports, constitutional references.

## 5) Current affairs bottleneck and AI solution

### Problem
- Aspirants spend 2-3+ hours/day collecting news but miss exam relevance mapping.

### AI pipeline
1. Ingest: The Hindu, PIB, PRS (06:00 IST scheduler).
2. Filter: remove low-relevance items.
3. Summarize: 80-120 word exam-oriented summary.
4. Map: attach GS paper/topic tags.
5. Generate: 10 daily MCQs + 2 mains prompts.
6. Revise: auto-create spaced revision cards.

### Outcome
- 15-minute brief with exam-oriented output instead of raw newspaper reading.

## 6) Ideal Mains answer writing session and AI evaluation

### Session design (45-60 min)
- 5 min: decode demand + directive words.
- 25 min: write 2 answers (10/15 marks pattern).
- 10 min: self-check with checklist.
- 10 min: AI rubric feedback and rewrite one answer.

### Evaluation rubric (UPSC-aligned)
- Relevance and demand coverage (0-4)
- Structure (intro-body-conclusion, headings, flow) (0-3)
- Evidence/examples/value-add (0-2)
- Word limit and presentation discipline (0-1)

### Typed + handwritten flow
- Handwritten upload -> OCR (Google Vision) -> cleaner -> rubric scorer.
- Return line-by-line improvements and model answer skeleton.

## 7) Competitive landscape and differentiation

### Major players
- Unacademy, BYJU'S, VisionIAS, ForumIAS.

### Typical gaps to exploit
- Low personalization despite huge content banks.
- Weak adaptive revision systems.
- Generic answer feedback (human bandwidth bottleneck).
- Current affairs not deeply linked to syllabus and PYQ patterns.

### Product edge
- Personal mentor-like adaptation daily.
- Syllabus-native retrieval + analytics-based weak-area targeting.
- Fast current affairs compression + revision integration.
- Affordable subscription with measurable progression metrics.

## Build roadmap (mapped to your sequence)
1. Syllabus DB (done in MVP)
2. Onboarding (done)
3. Personalised study plan (done)
4. Teaching engine (MVP done)
5. MCQ engine (MVP done)
6. Daily current affairs pipeline (MVP endpoint + production pipeline design)
7. Performance dashboard API (done)
8. Answer writing evaluator (MVP done)
9. Spaced repetition scheduler (done)
10. Flutter app (planned)
11. Hindi support (basic mode flag in MVP)
12. Payments (planned)
