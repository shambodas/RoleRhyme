# Resume-Scorer | Original project audit

**Developer** Shambo Das · **Inspected** 19 December 2026 · **Baseline** `3b6fc4de3317c4ec05280412fdfac076e53c5fc5`

This record precedes the new implementation. I inspected the working files under `D:\PROJECTS\Resume vs Job Description Match Scorer`, checked the tracked file list and recorded hashes of the eleven source, configuration and documentation files. The tracked tree started clean. The review included direct local calls using synthetic strings, without starting Flask or changing Git history.

## What happens when a user clicks Analyze

| Source | Observed behavior | Conversion decision |
|---|---|---|
| `frontend/index.html` | Vanilla HTML, CSS and JavaScript with Google Fonts. The form takes a PDF or DOCX resume and pasted job text. It posts the file to `/extract-text`, keeps the returned text in memory and posts both strings to `/analyze`. | Leave the UI behind. The host already handles conversation, attachments and formatting. |
| `app.py` | Flask serves `/` and `/health`. The multipart route checks the filename suffix and reads all bytes into memory. pypdf joins page text. python-docx joins nonempty paragraphs, omitting table cells. An empty extraction returns 422. The JSON route strips `resume` and `jd`, requires 50 characters each, then calls `analyze`. Direct execution starts debug mode on port 5000. | Use JSON on standard streams and have the host extract documents. Ask for pasted text if extraction is incomplete. |
| `src/preprocessor.py` | `clean_text` lowercases, removes links and email-like text, changes hyphens to spaces, strips punctuation except periods and word characters, removes standalone numbers and collapses whitespace. `tokenize` drops stopwords and one-character tokens. `get_ngrams` adds adjacent word pairs. | Replace both token paths with technical-token-aware processing. |
| `data/skills_database.py` | Six technical categories, 100 distinct technical strings and 13 soft skills. Some entries represent alternate spellings. The set-built flat list is unused by extraction. | Rebuild a canonical vocabulary and aliases inside the script. Keep interpersonal attributes out of technical coverage. |
| `src/skill_extractor.py` | Modifies the import path, matches exact members of the n-gram set and returns technical categories and soft skills. `compare_skills` takes the intersection, differences and fraction of **all** job skills, including soft skills. An empty job set returns 0.0. | Retain set arithmetic. Add explicit priority evidence and distinguish unavailable coverage from zero overlap. |
| `src/vectorizer.py` | Cleans both inputs again. Fits scikit-learn `TfidfVectorizer` on just this pair, with English stopwords, unigrams and bigrams, `min_df=1` and `max_features=500`. Returns cosine rounded to four decimals, a percentage rounded to one decimal and up to 20 positive features each. | Retain pairwise smoothed TF-IDF, frequency cap, cosine and percentage precision. Reimplement with standard Python. |
| `src/scorer.py` | `analyze` combines the two percentages, labels at 20, 40, 60 and 80, returns colors, skill lists, top terms, up to ten missing keywords, counts and canned suggestions. | Retain interpretable numbers. Replace UI labels and generic suggestions with evidence-based agent coaching. |
| `src/__init__.py`, `data/__init__.py` | Package comments only. | No package imports needed at runtime. |
| `README.md`, `requirements.txt` | Run notes, API contract and five unpinned dependencies. The README says “from scratch”, while the vectorizer and cosine actually use scikit-learn. | Write new instructions. Use the installed scientific stack solely for optional comparison. |
| `.git/`, `.venv/`, `__pycache__/` and nested caches | Local metadata, environment and cached bytecode. Some cache files are tracked. | Exclude all from distribution. |

No original files are to be modified, republished or shipped verbatim. Reuse is at the level of methodology, useful terminology and the familiar single-job field names.

## Numerical baseline and problems to reproduce

The original calculation is `round(0.6 * similarity_percent + 0.4 * match_rate, 1)`. Both inputs to that expression are already rounded to one decimal. scikit-learn's defaults combine raw frequency with smoothed inverse document frequency and L2 normalization. The 500-feature selection is based on total frequency, despite a source comment describing TF-IDF ranking. See the [vectorizer reference](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) and [feature extraction guide](https://scikit-learn.org/stable/modules/feature_extraction.html).

Strengths include a small comprehensible pipeline, explicit weights, exact token checks, stable sorted differences and no model API for scoring. The score lacks empirical calibration. Two documents only tell us what they share with one another.

- In a direct extraction probe, `C++ C# .NET Node.js React.js CI/CD REST API AWS SQL Machine Learning Natural Language Processing Python.` yielded only SQL, Node.js, Machine Learning and AWS. The cleaning step destroys symbols and retains the final dot. Three-word aliases cannot fit in two-token windows. Exact matching already helps separate Java from JavaScript.
- Identical `maintaining fixtures calibrating sensors` strings returned 100.0% text, 0.0% skills and 60.0% overall through `analyze`. This short probe bypassed the HTTP minimum. A missing denominator costs 40 points. An empty vocabulary can also raise an exception inside the vectorizer.
- Comparing two top-20 lists can label a term as absent even when present lower down. Stopword removal can join unrelated words. Alias duplicates can count twice. Gaps are alphabetical with no distinction between mandatory and optional items.
- `generate_suggestions` takes a parameter named `similarity_percent` but receives the overall score. Advice to add missing skills can encourage unsupported claims. No evidence ties the color bands to hiring outcomes.

## Trust boundaries and provenance

The upload code places no explicit size or page bound on reads and assumes a filename implies format. The JSON route assumes a mapping and strings. Error responses include exceptions and tracebacks. The [Flask debugging guide](https://flask.palletsprojects.com/en/stable/debugging/) warns against deploying its debugger. The UI interpolates current fixed suggestions via HTML and makes an external font request. There is no evidence here of resume text being sent to the font provider. A failed replacement upload can leave the previous extracted text selected. These are source review findings, not an exploitation test.

No project LICENSE, explicit grant in the README, or third-party skill-list attribution was found. The developer describes this as their project. Ownership of every contribution cannot be established by inspection. No open-source license is being assigned. Confirm distribution rights for any third-party contributions before selling. See [GitHub's licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

The installed Python 3.13 environment reports Flask 3.1.2, scikit-learn 1.7.2 and pypdf 6.11.0 as BSD-3-Clause, python-docx 1.2.0 as MIT and NumPy 2.3.3 with a BSD-style core notice and bundled component notices. NumPy is listed but has no direct project import. The frontend links to Inter through Google Fonts. No downloaded dataset, trained model, font, library code or dependency distribution is needed for the converted product. This is an inventory of observed artifacts, not a complete transitive license clearance.
