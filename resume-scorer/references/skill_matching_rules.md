# Interpret mentions carefully

The embedded catalog is English-oriented. Longest contiguous aliases take precedence within each list item. Case and many hyphen variants are normalized. A single concept counts once, even when repeated under multiple spellings.

| Spelling in the source | Display |
|---|---|
| JS, JavaScript | JavaScript |
| ML, machine-learning | Machine Learning |
| NLP, natural language processing | Natural Language Processing |
| Postgres, PostgreSQL | PostgreSQL |
| K8s, Kubernetes | Kubernetes |
| React.js, ReactJS, React | React |
| cpp, C++17 | C++ |
| RESTful APIs, REST API | REST API |

Java and JavaScript are independent. C, C++ and C# are distinct tokens. Embedded C counts as one specific concept. GitHub Actions does not separately imply GitHub or Git. Lowercase “go” is treated as an ordinary verb. Acronyms and names such as R, C, Go, Spark or React still need human context.

**Required** follows cues such as “must”, “mandatory” or a Requirements heading. **Preferred** follows cues such as “optional”, “bonus” or “nice to have”. A recognized heading can carry across lines. A local cue overrides the heading. Missing or conflicting evidence is uncertain. Repeated opposing explicit cues remain uncertain.

The engine excludes technical mentions found only in resume clauses starting with a recognized denial such as “I have no experience with” or “never used”. These appear under `denied_skills`. The words still affect text similarity and keyword diagnostics. A separate positive mention restores credit but merits review. The rule covers only a few English constructions. Mixed clauses, indirect negations and lists of alternatives can still distort coverage. Check flagged terms against the source.

Use original wording to separate an omitted description from an actual learning gap. Preserving every word's meaning matters more than repeating the vocabulary. Keywords are a curated list of literal professional terms such as “incident response” and “data validation”. An unlisted synonym may describe real work without registering. Mention additional relevant phrases from the job separately as qualitative observations.
