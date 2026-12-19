# Creator draft · Resume Scorer 1.1.0

**Suggested listing name** — Resume Match and Skill Gap Coach Across Occupations

**Summary** — Compare your resume with up to ten job posts, see which job requirements your experience supports, and get practical edits that stay true to your work.

## What it does

- Score how closely your resume matches the wording and job skills in a job post.
- Separate likely required skills from preferred and unclear mentions.
- Highlight the projects and experience worth moving up your resume.
- Suggest factual bullet edits and identify specific skills to practice.
- Compare up to ten roles against one resume with a ranked table.

## Who it helps

| Audience | Benefit | Request to try |
|---|---|---|
| Care and education professionals | Check required qualifications and transferable skills | “Which patient care requirements are missing from my resume?” |
| Trades and operations workers | Spot missing tools, processes and credentials | “Compare my experience with these field service jobs.” |
| Engineering students | Translate a project into a relevant bullet | “Compare my project resume with this internship and tighten the first bullet.” |
| Backend and data developers | Find required technologies missing from the description of their work | “Which skills can I already back up, and what should I learn?” |
| Career changers | Distinguish transferable evidence from experience still to build | “Show which parts of my old job relate to this data role.” |
| Job seekers choosing where to apply | See which role best matches their documented experience | “Compare my resume with these three postings and explain the biggest trade-off.” |

## About this skill

A job posting can ask for a long list of skills. It can be hard to tell which gaps need a clearer example and which need hands-on practice. This skill connects each suggestion to what you actually wrote.

### How it works

Share your own resume and one or more job descriptions with your agent. A Python script compares the texts, counts job skills and identifies gaps. Your agent checks the original wording, explains the strongest evidence, and suggests a focused edit. Ask for JSON if you want to keep the numerical results.

### Frameworks and tools

The scorer runs in the agent's Python environment using the standard library. It uses TF-IDF cosine similarity and a vocabulary of over 12,000 skills and knowledge concepts. It recognizes common equivalents such as Postgres and PostgreSQL. The script requires no model key or external scoring service.

This service uses the ESCO classification of the European Commission. The vocabulary adapts selected English ESCO v1.2.1 labels and adds common workplace terms.

### How consistent are the results?

The same text and engine version produce repeatable numbers. You can see the matching terms and how each component contributes. The agent uses the source documents to explain what the numbers miss, including experience you explicitly say you lack.

### Use cases

Prepare an internship application, review a clinical resume before applying, compare teaching and training roles, or rerun a comparison after a factual revision.

### Known limitations

Works best with English descriptions across occupations. Ambiguous requirements, negations, unfamiliar technologies and extraction errors can affect the result. Scores reflect wording and skill mentions. They cannot establish proficiency, predict recruiting outcomes or reproduce a specific ATS. Designed for a job seeker's own resume only.

## Getting started

Use a compatible agent connected to Agensi. After obtaining access, ask it to use this skill by name. Paste your resume and the posting, or attach documents that the host can read. For a comparison, label each posting. The agent handles the Python step. If extraction fails, provide plain text. If execution is unavailable the agent cannot give a verified score.

## Technical details and permissions

- **Requires** — Python 3.10 or newer and an agent that can run the supplied script with standard input and output.
- **Optional host capability** — text extraction from your attachments, including PDF or DOCX.
- **Files** — the host reads user-provided documents and creates then removes a temporary script. The script takes plain text through a pipe and returns JSON without creating files.
- **Network and services** — the scorer makes no network calls. No separate service connection, paid Agensi tool or additional API credential is required for scoring. Host and marketplace connectivity and their data policies still apply.
- **Limits** — one resume, up to ten descriptions, 50,000 characters per document and 1,000,000 bytes per request. Remove contact and sensitive details before sharing.

## See it in action

**Request with synthetic attachments** — “Compare my resume with this backend developer job. Which missing requirements should I check first, and can you improve one bullet using only my experience?”

**Example response**

## Backend developer — Resume-to-job match

**Overall match 47.3%** · Your strongest evidence is the Python service that validates sensor readings. It uses four of the six required technologies. The description leaves open how clients called the service and where you ran it.

| Measure | Result | Weight |
|---|---:|---:|
| Text similarity | 37.2% | 60% |
| Skill coverage | 62.5% | 40% |
| Professional keywords | 50.0% | Diagnostic only |

### What the documents show

- **Required matches** include Python, FastAPI, PostgreSQL and Docker. The job also prefers GitHub Actions, which you used for CI/CD.
- **Missing mentions** include AWS and REST API from the required list, plus Kubernetes from the preferred list.
- **Shared phrases** include data validation and unit testing. Monitoring and incident response are absent. Writing testing documentation is evidence of documentation work. Clarify what you tested with pytest before claiming broader test ownership.

### What to change first

1. **Lead the Projects section with the service.** Connect validation, persistence and packaging to one concrete task. Keep pytest and GitHub Actions in an adjacent bullet.
2. **Check the interface.** Did the service expose REST endpoints for sensor readings? If so, describe one operation you implemented. FastAPI alone does not establish a REST design.
3. **Separate deployment experience from learning plans.** If you deployed the service on AWS, name the service and your responsibility. Otherwise, practice deploying a synthetic test service and monitoring failures before adding that experience. Kubernetes can come later.

### Bullet edit

**Before** — “Built a Python service with FastAPI and PostgreSQL to validate sensor readings.”

**After** — “Built a Python service with FastAPI and PostgreSQL to validate sensor readings and packaged it with Docker.”

The packaging detail comes from the final resume sentence. There is no evidence for a latency improvement or a deployment scale.

### Assessment

Start with the interface question. It may reveal relevant experience you already have. The score combines pairwise TF-IDF cosine similarity and recognized skill coverage. It measures wording and mentions, cannot verify proficiency, and does not predict an ATS result or hiring outcome.

## FAQ

**Will adding the same word repeatedly improve my result?** Repeated skill mentions count once. Repetition can change text similarity and make a resume harder to read. Show how you used a skill instead.

**What does N/A mean?** The job has no recognized terms for that measure. When skill coverage is unavailable, the overall score uses only text similarity.

## Creator-only submission notes

- **Recommended introductory price** — US$5.00 one time. This is a suggestion for a focused, reusable tool. No price has been set and buyer demand has not been tested.
- **Suggested primary category** — Productivity. Secondary choices are Education & Learning and HR & Recruiting, with the self-review scope kept explicit.
- **Tags** — resume, CV, job search, job description, skill gaps, job skills, career development, resume tailoring, Python, internships.
- **Search keywords** — resume match, job fit, CV review, keyword gaps, job comparison, technical resume, graduate jobs, career switch.
- Use the plain-language title above in the listing form. Availability remains unverified. Review the auto-detected permissions and use the supplied synthetic attachments when reproducing the example. Keep this note outside the buyer-facing description. Nothing has been submitted.
