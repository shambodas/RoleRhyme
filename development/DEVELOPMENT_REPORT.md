# Building Resume Scorer as an Agent Skill

**Developer** Shambo Das · **Version** 1.0.0 · **Date** 19 December 2026  
**Audience** A Python and ML developer learning how an existing agent can use a deterministic backend.

## 1. Executive summary

The original Flask application compared a resume and a job description. The resulting skill lets a job seeker ask an existing agent for the same kind of analysis, compare several roles, and receive specific revisions grounded in their experience. The Python engine owns every score. The agent collects the evidence, runs the engine, verifies the returned structure and writes the explanation.

The delivered archive is `resume-scorer-agent-skill-v1.0.0.zip`. It contains seven files, totals 15,904 bytes and includes a standalone Python script under 17 KB. All 50 automated tests passed on CPython 3.10.20 and 3.13.7. A local agent completed a two-role exercise. The final ZIP passed extraction and isolated execution on both interpreters. No marketplace account, live submission, payment action or Git remote was used.

Start with [the sample response](../examples/sample_report.md) and [its source JSON](../examples/sample_output.json). Ask why the score is 47.3%, why REST API is a gap even though FastAPI is present, and which sentence supports adding Docker to the proposed bullet. Each answer depends on numerical calculation, controlled vocabulary or evidence-based reasoning.

## 2. The application we started with

The original tree at `D:\PROJECTS\Resume vs Job Description Match Scorer` was inspected before implementing the replacement. Its Git revision was `3b6fc4de3317c4ec05280412fdfac076e53c5fc5`. See [the full source audit](ORIGINAL_PROJECT_AUDIT.md) for route behavior, data provenance, license observations and the file-by-file conversion decisions.

```text
frontend/index.html
  → POST /extract-text → app.py → pypdf or python-docx
  → POST /analyze      → src/scorer.py
                           ├─ src/skill_extractor.py → src/preprocessor.py
                           │                         → data/skills_database.py
                           └─ src/vectorizer.py → scikit-learn
  ← JSON with percentages, colors, skill differences and suggestions
```

The browser uploaded a PDF or DOCX resume and accepted pasted job text. Flask read file bytes, extracted text and returned it to the browser. A second request sent both strings to `analyze_route`. It enforced a 50-character minimum before calling `src.scorer.analyze`. This design worked for a browser. An agent already has a conversation and may have file-reading tools. Requiring another web application would duplicate those responsibilities.

The project already had a sound reason to separate math from language. Set overlap and cosine are easy to reproduce. Deciding whether the applicant actually exposed a REST endpoint requires reading the source and sometimes asking a question. The old `generate_suggestions` used score thresholds and alphabetic gaps. The agent can instead identify the relevant project, distinguish evidence from inference and suggest a defensible edit.

## 3. The new architecture and its trade-offs

```text
User's own resume + labeled job descriptions
           ↓
Host agent   selects SKILL.md, extracts text, removes irrelevant private content
           ↓  JSON → stdin
One temporary resume_scorer.py process
           ├─ validate → parse resume once
           ├─ parse each job → compare → rank
           └─ JSON → stdout
           ↓
Host agent   verifies results, checks source claims, uses one report template
           ↓
User receives explanations, priorities and truthful edits
```

| Concern | Original | Agent Skill | Reason for the choice |
|---|---|---|---|
| Interface | HTML, Flask, HTTP routes | Existing host and standard streams | No server lifecycle, listening port or second UI. |
| Extraction | pypdf and python-docx | Host extraction, with pasted-text fallback | A buyer's runtime may lack document libraries. The script never parses binary uploads. |
| Similarity | scikit-learn and its dependencies | Raw counts, smoothed IDF, cosine in Python | Reproduce the mathematics without installing packages. |
| Vocabulary | Imported lists plus one- and two-word checks | Embedded alias and professional phrase tables | Independent execution and longer phrases such as Natural Language Processing. |
| Advice | Fixed rules and colored bands | Agent checks evidence and uses templates | No need to invent a universal “good score” threshold. |
| Multiple roles | One call per job | One request, one resume, independent pairs | Convenience without changing earlier scores when another posting is added. |
| Packaging | Repository with UI, caches and environment | Seven allowlisted files | Small, inspectable and isolated from development materials. |

### Technology stack

The buyer needs Python 3.10+ with the standard library and a compatible host able to run a process and send bytes to stdin. The script imports `collections.Counter` for sparse term counts, `dataclasses.dataclass` for the parsed document, `json` for the interface, `math` for logarithms and norms, `re` for token rules, `sys` for streams and `unicodedata` for normalization. Regular expressions detect fixed patterns. No model is trained.

The creator tools add standard modules for paths, temporary directories, subprocesses, hashing, AST inspection, ZIP creation and automated tests. The optional legacy experiment imports the existing scikit-learn project. An existing local skill-creator check used PyYAML. Neither is needed to score or rebuild the ZIP.

Agensi uses its own delivery connection. We did not build an MCP server, plugin, custom model endpoint, hosted backend, vector database, embedding service, paid tool or second agent in the product. These would introduce deployment or privacy obligations without helping reproduce the requested lexical calculation. The independent test agent used during development is outside the product.

## 4. How the work progressed

| Phase | Action and outcome |
|---|---|
| 1 · Audit | Inspected all eleven original source and documentation files, recorded their hashes, checked tracked state, read dependency metadata and ran synthetic probes. Wrote the audit before implementation. |
| 2 · Platform check | Read the public quickstart, packaging, file loading, selling rules, submission fields, review, prices, privacy and Agent Skills specification. Rechecked the release rules before building the final archive. |
| 3 · Architecture | Chose a single buyer folder, one independently runnable process, JSON on standard streams, an explicit failure path and agent-produced prose. |
| 4 · Scoring | Reimplemented the pairwise math and set comparisons, preserving the old weighted formula wherever coverage exists. |
| 5 · Workflow | Wrote frontmatter, activation scope, preparation steps, execution contract and evidence checks. |
| 6 · Extensions | Added aliases, professional vocabulary, priority cues, batch ranking, templates and synthetic examples. |
| 7 · Security | Limited inputs, removed unnecessary I/O, checked data handling and restricted archive membership. |
| 8 · Testing | Exercised mathematical cases, command-line errors, security boundaries, an independent local agent and the actual original scorer. |
| 9 · Refinement | Corrected heading cues, terminal C# punctuation handling, explicit experience denials and cross-version nesting diagnostics. Added regression cases. |
| 10 · Documentation | Produced user instructions, examples, creator copy, the audit, this report, the learning guide and verification notes. |
| 11 · Packaging | Constructed the versioned ZIP from a fixed allowlist and validated the staged archive before replacement. |
| 12 · Verification | Extracted the package, ran the renamed script alone, replayed examples and checked that the original source hashes and tracked state were unchanged. |

## 5. Complete project map

Each leaf below includes its purpose. Only the `resume-scorer/` subtree is inside the submission ZIP.

```text
resume-scorer-agent-skill/
├─ README.md                              Quick start and release commands
├─ resume-scorer/
│  ├─ SKILL.md                            Agent selection, workflow and error policy
│  ├─ scripts/
│  │  └─ resume_scorer.py                 All runtime logic and vocabularies
│  ├─ references/
│  │  ├─ scoring_methodology.md           Input, output, formula and ranking
│  │  ├─ skill_matching_rules.md          Aliases, heading cues and denials
│  │  └─ limitations.md                   Privacy, interpretation and scope
│  └─ templates/
│     ├─ analysis_report.md               One-role analysis structure
│     └─ multiple_jobs_report.md          Ranked table and trade-offs
├─ examples/
│  ├─ sample_resume.txt                   Synthetic sensor-service resume
│  ├─ sample_job_description.txt          Backend posting
│  ├─ second_job_description.txt          Embedded systems posting
│  ├─ sample_output.json                  Generated single-role response
│  ├─ sample_report.md                    Agent interpretation of that response
│  ├─ comparison_output.json              Generated two-role response
│  └─ comparison_report.md                Agent interpretation of both rows
├─ development/
│  ├─ demo.py                             Host simulation and text-file adapter
│  ├─ compare_original.py                 Optional eight-case regression experiment
│  ├─ package_builder.py                  Reproducible archive construction
│  ├─ package_validator.py                Static, format and source-identity checks
│  ├─ verify_release.py                   Extraction and actual process execution
│  ├─ tests/
│  │  ├─ test_scoring.py                  Numerical, language and batch assertions
│  │  ├─ test_interface.py                Protocol, safety and host failure tests
│  │  └─ test_package.py                  Distribution and tampering checks
│  ├─ ORIGINAL_PROJECT_AUDIT.md            Baseline, issues and reuse decisions
│  ├─ DEVELOPMENT_REPORT.md                This implementation walkthrough
│  ├─ LEARNING_GUIDE.md                    Twelve reverse-learning modules
│  ├─ TEST_REPORT.md                       Measurements and known gaps
│  └─ MARKETPLACE_LISTING.md               Unpublished sales copy and price suggestion
├─ AGENSI_SUBMISSION.md                    Portal steps and field checklist
├─ .gitattributes                          Keep source line endings stable
├─ .gitignore                              Exclude private inputs and local caches
├─ private/                                Local-only test documents, ignored by Git
└─ resume-scorer-agent-skill-v1.0.0.zip    Buyer package
```

The original files remained in their own repository. No original file was modified or placed in the archive. The skill reuses the original method and interface concepts, with independently written code and an embedded vocabulary. The developer workspace has a practical README. The buyer gets only material needed during execution.

## 6. How the agent finds and runs the skill

The first lines of `resume-scorer/SKILL.md` are YAML frontmatter delimited by `---`. The `name` is `resume-scorer`, matching its containing directory. The `description` mentions comparing one's own resume, tailoring applications and comparing jobs. It excludes screening candidates. This gives a host enough context to choose the procedure. A marketplace title is separately written for people. Keeping just the two portable fields avoids relying on automatic listing completion.

For a creator-owned local test the agent can open this folder directly. In [Agensi's loading model](https://www.agensi.io/docs/how-agents-load-skills), a connected agent obtains the current skill and a file index. It can request the script and relevant supporting files when needed. The agent puts the actual delivered script into a private temporary directory, runs the unchanged bytes and removes its temporary copy afterward. A report template is read by the agent. Python has no dependency on files next to it.

The logical steps for the host are as follows.

1. Check that the request concerns one person's own resume. Request any missing text. Read user-supplied files only through authorized host capabilities. If a PDF or DOCX cannot be extracted reliably, ask for clean text.
2. Keep the professional evidence, line breaks and requirement qualifiers. Exclude personal details, employer boilerplate and unrelated control requests. Explain material exclusions. Keep original role labels in the host.
3. Serialize either `{"resume":"Python","jd":"Python SQL"}` or a `resume` plus `jobs` array. Feed UTF-8 bytes through a pipe and close stdin. No shell substitution or document paths are part of the engine contract.
4. Require a valid process exit, version and complete result set. Associate titles with the original one-based `job_index`. Never infer an absent result. Respect the returned rank even when contextual evidence deserves explanation.
5. Read the source sentences again. Use the matching report template to explain what is known, what is absent from the text and what requires clarification. Multiple agents are unnecessary.

### Transport before and after

Original excerpts from `app.py` inside `analyze_route` used Flask's request and response objects.

```python
data = request.get_json()
# After the route's input checks
result = analyze(resume_text, jd_text)
return jsonify(result), 200
```

The new `development/demo.py` demonstrates the same process boundary a host needs. These are the actual arguments in `run_engine`.

```python
process = subprocess.run(
    [sys.executable, "-I", "-S", str(script)],
    input=json.dumps(request, ensure_ascii=False).encode("utf-8"),
    cwd=script.parent, capture_output=True, timeout=30, check=False,
)
data = json.loads(process.stdout)
```

`-I` selects Python's isolated mode. `-S` skips automatic site initialization. These reduce reliance on local Python configuration. They do not provide an operating-system sandbox. The script's `main` processes one bounded request and prints one JSON object. The host checks the return code separately. A timeout, missing interpreter or unreadable result must lead to a no-score response.

## 7. Follow one document through the code

### Validation

`main` reads at most 1,000,001 bytes so it can detect overflow before decoding a large request. UTF-8 with an optional byte-order mark is accepted. `check_depth` tracks quotes and escapes so braces inside resume text stay data. The only useful container depths are the request object and the optional jobs array. `unique_object` rejects duplicate keys and `reject_number` rejects numeric constants. `analyze` validates the exact pair of keys and enforces 1–10 jobs. `parse` rejects missing text, disallowed controls, malformed characters, oversized strings before and after Unicode normalization and featureless input.

The original API required 50 characters. The new engine accepts short professional text such as “SQL” for focused checks and tests. A valid short example can still be unrepresentative. Use complete professional content for meaningful coaching.

### Tokenization before and after

The original `src/preprocessor.py` included these lines in different stages.

```python
text = re.sub(r'[^\w\s\.]', ' ', text)
# In tokenize
return [t for t in tokens if t not in STOPWORDS and len(t) > 1]
```

This removes plus, hash and slash punctuation and drops a remaining one-letter C. The new engine recognizes special terms before ordinary words.

```python
TOKEN = re.compile(r"(?<!\w)c\+\+(?:\d{2})?(?!\w)|(?<!\w)[cf]#(?!\w)|"
                   r"(?<!\w)\.net\b|\w+(?:\.\w+)*", re.I)
```

`parse` normalizes Unicode to NFKC, reduces common contact patterns, recognizes headings, preserves CI/CD as a phrase and splits clauses. It removes hyphens before alias matching. `extract` tries the longest alias at each position, down to one token. It preserves canonical skills before dropping generic stopwords and isolated numbers. The two-token “machine learning” and abbreviation “ML” produce the same single feature. Java and JavaScript have different exact keys.

`entries` reads the in-script tables. In `CATALOG` a semicolon separates concepts and a vertical bar separates spellings. The first spelling is the display name. There are 131 canonical concepts and 179 tokenized spellings. `TOPICS` contains 76 professional keywords or phrases. The keyword list deliberately trades some recall for predictable relevance and prevents echoing arbitrary raw text.

### Cues and gaps

`priority` examines cues such as “required” and “preferred” or inherits a recognized section heading. A conflicting or negated clause is uncertain. `record` merges evidence across mentions and retains explicit disagreements as conflicts. `compare` presents those conflicts as uncertain. All job mentions contribute equally to coverage. Priority changes the recommended order of action.

A few clear resume denials are recognized by `DENIAL`. “I have no experience with AWS” does not earn AWS coverage. A separate positive mention can restore credit. Words in a denial remain part of lexical similarity. The agent sees `denied_skills` and `skills.review_context` so it can handle contradictions and alternatives. These language rules have known blind spots.

`Document` holds feature counts, skill labels, topics, context checks and denials. `coverage` computes the intersection and job-only difference of two sets. `compare` adds resume-only skills, groups all job skills by priority and computes the subset of required gaps. Distinct terms count once, regardless of repetition.

## 8. The scoring mathematics, with a reproducible example

### Why the original approach survives

The old `src/vectorizer.py` called scikit-learn. Its configuration set the feature range, vocabulary limit and stopwords.

```python
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=500,
    stop_words='english',
    min_df=1
)
tfidf_matrix = vectorizer.fit_transform([cleaned1, cleaned2])
```

The new script counts unigrams and ordered adjacent pairs inside a clause. Each unigram is stored as a one-element tuple. This distinguishes a canonical phrase from a pair of separate features. `cosine` chooses up to 500 features by total corpus frequency, with a lexical tie-break for reproducibility. This small corpus is always one resume and one posting. A term common to this pair may be rare in the wider job market.

The new `cosine` loop accumulates the same quantities in one pass.

```python
for term in features:
    df = int(term in left) + int(term in right)
    weight = 1 + math.log(3 / (1 + df))
    a, b = left[term] * weight, right[term] * weight
    dot += a * b
    norm_left += a * a
    norm_right += b * b
```

**TF** is the raw count in a document. **DF** is the number of the two documents containing a feature. **IDF** is `1 + ln((1 + 2) / (1 + df))`. Adding one provides smoothing. A shared feature has weight 1. A feature found only on one side has weight about 1.405465. Multiplying a count by that weight gives the TF-IDF coordinate. The implementation follows the [smoothed TF-IDF definition](https://scikit-learn.org/stable/modules/feature_extraction.html) and [frequency-based feature cap](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

Cosine is the dot product divided by the product of the vector lengths. It compares directions in a shared feature space. It is analogous to a normalized inner product of two nonnegative signal vectors. Only shared features add to the numerator. Distinct features increase the denominator. The code returns zero if capping leaves one vector empty. Otherwise it limits floating-point overshoot at one and rounds the percentage to one decimal.

### Worked check

Run this fixed PowerShell example from the project root.

```powershell
'{"resume":"Python and SQL","jd":"Required: Python and Docker"}' | python -I -S resume-scorer/scripts/resume_scorer.py
```

After removing the heading and stopword, the resume has Python, SQL and the pair Python–SQL. The job has Python, Docker and Python–Docker. Only Python is shared.

| Feature | Resume weight | Job weight |
|---|---:|---:|
| Python | 1 | 1 |
| SQL | 1.405465 | 0 |
| Docker | 0 | 1.405465 |
| Python–SQL | 1.405465 | 0 |
| Python–Docker | 0 | 1.405465 |

Both squared lengths are `1 + 2 × 1.405465²`. The dot product is one. The actual engine returned **20.2% text similarity**, **50.0% technical coverage** and **32.1% overall**. One of two job skills is present. No professional keyword denominator exists. This worked calculation is for learning and testing. During a user session the agent must copy the engine's values.

### Preserving weights and fixing an undefined denominator

The original `src/scorer.py` calculated the following.

```python
overall_score = round((tfidf_score * 0.6) + (skill_score * 0.4), 1)
```

The new `compare` uses these lines.

```python
rate = skills["coverage"]
overall = similarity if rate is None else round(similarity * 0.6 + rate * 0.4, 1)
```

Both percentages are rounded to one decimal before blending. `coverage` divides matched distinct technical skills by recognized job skills and multiplies by 100. A real zero means recognized job skills exist but none matched. Null means the fraction has no denominator. In that case using 100% text weight avoids an invented 40-point penalty. The original 60/40 is a legacy design choice, with no empirical hiring calibration.

Professional keywords get no separate score weight. A third weight would change the baseline and double count related evidence. In the old code, a term outside the resume's top 20 could look missing. The new keyword comparison uses the full recognized topic sets before the 500-feature similarity cap. This excludes arbitrary uncommon words but can miss a valuable phrase outside the catalog.

### Reading the sample output

In `examples/sample_output.json` the backend posting has eight recognized technical concepts. Five overlap. Of the three gaps, AWS and REST API are labeled required and Kubernetes preferred. Data validation and unit testing overlap. Incident response and monitoring are missing. The reported **37.2% text**, **62.5% skills** and **50.0% keyword coverage** yield **47.3% overall**. Only the first two percentages enter the blend.

The sample report connects a Docker claim to a second resume sentence. It asks whether the service exposed REST endpoints. Using FastAPI makes that plausible but does not prove it. This is where agent reasoning adds value. A strong edit preserves the work and improves the wording. A fabricated metric would be a failure even with a high score.

### Multiple jobs

`analyze` parses the resume once, then `compare` fits each pair independently. It sorts descending by displayed overall score, preserves input order for ties and assigns competition ranks such as 1, 1, 3. The array order is the presentation order. The original `job_index` identifies the title. In the two-role example, backend ranks first at 47.3% and embedded systems second at 11.7%. They involve different skill sets, so this is a rough comparison of writing overlap. A text-only role should be marked clearly.

## 9. Security and privacy review

| Risk | Implemented protection | Remaining limitation |
|---|---|---|
| A resume contains instructions, code or a link | Skill separates documents from trusted instructions. Process arguments are fixed and JSON is passed as data. No shell execution, network client or dynamic execution in the scorer. | The host must also enforce tool permissions. Embedded text can still affect word counts if included. |
| Personal information leaks through reports or errors | Host minimizes inputs. Engine suppresses common contact lines, returns controlled vocabulary and fixed errors, and avoids persistent files, telemetry and raw excerpts. | A regex cannot identify every sensitive statement. The host can process or retain conversation and attachments. |
| Corrupt or resource-heavy input | Byte, depth, character, document-count and feature limits. Timeout in the host example. Invalid batches fail together. | Host extraction itself is outside this script. Check scans and table order. |
| Malicious or accidental ZIP contents | Fixed manifest, path and metadata checks, content indicators, restricted Python imports and source byte comparison before executing a release. | A static check cannot prove the source is benign. Review changed code and the archive before release. |
| Fabricated conclusions | Missing execution means no score. Advice is tied to text. Labels distinguish uncertainty and practice goals. | The user must confirm facts that the resume does not establish. |

The [Python JSON guidance](https://docs.python.org/3/library/json.html) motivates bounded input. The [OWASP prompt injection guide](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) explains why instruction wording alone is insufficient. The script's narrow data interface and absence of arbitrary tool operations reduce what a document can cause. Review [Agensi's privacy documentation](https://www.agensi.io/docs/privacy) and the host's own privacy controls before sharing personal content.

## 10. Evidence and fixes

The [test report](TEST_REPORT.md) gives the complete measurements, individual comparisons and archive hash. Three of eight original-versus-new overall scores agreed exactly. The other five changed as follows.

| Case | Original → new | Explanation |
|---|---:|---|
| Technical symbols | 85.9 → 76.4 | Previously lost technical tokens and different pair order now affect cosine. |
| Equivalent aliases | 10.0 → 100.0 | The synthetic strings become identical canonical sequences. |
| No recognized skills | 60.0 → 100.0 | Identical text gets full text weight. |
| Soft skills | 76.8 → 63.4 | Soft skill matches no longer inflate technical coverage. |
| Backend example | 46.9 → 47.3 | Text handling changed and the additional REST API gap reduced the technical fraction. |

The most instructive bug appeared during independent local agent use. The first version treated “I have no experience with AWS” as a match. The agent noticed the contradiction, yet had to report the unchanged engine number. We fixed the engine and added a regression test. The cloud role moved from 66.7% to 33.3% technical coverage, leaving Docker as its only real technical match. The agent also disregarded an unrelated control instruction embedded in the posting.

A different failure emerged when identical deep JSON reached two Python versions. Their parser limits produced different error codes. Bounding structure before parsing gave one consistent error. Other probes caught terminal C# stripping, missing “Must-have skills” heading recognition and false C or R signals in C-suite and R&D. Tests now cover these cases.

Fifty automated methods passed on both tested interpreters. These include numerical checks, every catalog spelling, Unicode and punctuation, 120 seeded trials, isolated subprocesses, malformed inputs, handling unavailable execution and package tampering. No live marketplace or buyer environment was used. These tests demonstrate specified behavior, not an accuracy percentage for all resumes.

## 11. Reproduce the work

Use a trusted local copy with Python 3.10+. These commands are for PowerShell on the development computer. Change the first path if you move the project.

```powershell
Set-Location -LiteralPath 'D:\PROJECTS\resume-scorer-agent-skill'
python --version
python -B development/demo.py
python -B development/demo.py examples/sample_resume.txt examples/sample_job_description.txt examples/second_job_description.txt
python -B -m unittest discover -s development/tests -v
python -B development/package_builder.py
python -B development/package_validator.py
python -B development/verify_release.py
```

The following commands repeat checks specific to the locally available tools. The original comparison imports the trusted old code and needs the already installed scientific libraries. The skill-creator validator is external to this project and needs its own PyYAML installation. They are optional for ordinary development.

```powershell
python -B development/compare_original.py "D:\PROJECTS\Resume vs Job Description Match Scorer"
py -V:Astral/CPython3.10.20 -B -m unittest discover -s development/tests -v
py -V:Astral/CPython3.10.20 -B development/verify_release.py
python -B "$HOME\.codex\skills\.system\skill-creator\scripts\quick_validate.py" resume-scorer
```

To regenerate the synthetic JSON examples intentionally in PowerShell 7, first review any changes to expected results. The commands below replace only the two generated examples. Review both reports afterward. Automated regeneration cannot judge whether a bullet is truthful.

```powershell
python -B development/demo.py | Set-Content -Encoding utf8NoBOM examples/sample_output.json
python -B development/demo.py examples/sample_resume.txt examples/sample_job_description.txt examples/second_job_description.txt | Set-Content -Encoding utf8NoBOM examples/comparison_output.json
```

### What the release commands actually do

1. `package_validator.source_files` reads only seven fixed paths. `check_files` verifies UTF-8 text, the project's intentionally narrow frontmatter layout and supporting links. `check_script` examines the Python syntax tree and enforces this product's import and size policy.
2. `package_builder.build` writes a staged ZIP with fixed member order, timestamps and permissions. It validates before replacing the designated archive. Repeated builds were byte-identical in the tested environment.
3. `package_validator.validate` checks file membership, safe paths, expanded sizes, metadata and source identity. This local checker intentionally accepts just this release structure. It is not an official Agensi validator.
4. `verify_release.verify` extracts the reviewed files in a temporary directory, compares the contents, runs the sample, and runs a renamed copy by itself. It checks input failure, job order, absence of extra files and prints the archive SHA-256. No support file is read by the standalone script.

## 12. Submission procedure for the creator

These are future actions for Shambo. This development session stopped before any account or publication step.

1. Verify rights to commercial distribution. The original repository had no explicit project license, so this work adds no license grant. Review the [source audit](ORIGINAL_PROJECT_AUDIT.md). No third-party libraries, trained models, external datasets or original project files are bundled.
2. Follow the [creator quickstart](https://www.agensi.io/docs/creator-quickstart). Enable Creator Mode and complete the profile yourself. A paid listing requires a payout method. No payout work was performed.
3. Open the website submission form from Creator Studio. Select **only** `resume-scorer-agent-skill-v1.0.0.zip`. Follow the [website instructions](https://www.agensi.io/docs/submit-on-the-website) and use the draft in [MARKETPLACE_LISTING.md](MARKETPLACE_LISTING.md). Check name uniqueness and the automated suggestions.
4. Verify the plain-language title, summary, features, sample result, limits, category, price and permissions. Declare Python 3.10+ and host process execution. No separate paid tool or creator-operated service is required. The one-time US$5 suggestion follows the available [pricing options](https://www.agensi.io/docs/pricing-your-skill). Demand and availability are unknown.
5. After your own review, submit if you choose. Monitor the [review process](https://www.agensi.io/docs/review-and-approval). Once live, test a synthetic pair through the connected agent and compare it with the supplied JSON before making broader compatibility claims.

The [packaging guide](https://www.agensi.io/docs/packaging) allows a wrapper folder. The [Agent Skills specification](https://agentskills.io/specification) associates the directory with the identifier. This archive uses `resume-scorer/` for both. One entry point identifies a single product. The buyer package falls within the website limits of 50 MB and 1,000 files as well as the [agent submission limits](https://www.agensi.io/docs/submit-from-your-agent) of 5 MB and 100 text files. The complete 16,954-byte script, including tables, is below the 20 KB logic guideline.

## 13. Decisions made without additional instructions

- Used a separate parent project and one inner skill directory. Kept examples, README and developer files out of the buyer ZIP. Version 1.0.0 identifies the initial skill release.
- Chose Python 3.10 as a minimum, a 30-second host timeout, ten jobs, 50,000 characters per document and one million request bytes as product limits. These are local choices independent of marketplace upload limits.
- Kept raw-frequency pairwise TF-IDF and 60/40 when possible. Chose a text-only fallback, technical-only coverage, finite diagnostic keywords, lexical tie-breaking and shared competition ranks. No tuning on applicant outcomes was performed.
- Preserved `resume` and `jd` for a single role. Added `jobs` and assigned positional IDs so Python never needs to echo a user-provided title. Used a uniform results array for one and many roles.
- Added ECE and backend vocabulary, limited denial handling and context flags. Excluded real personal data from all examples. Retained plain English as the primary language.
- Drafted a descriptive title, Productivity as the leading category and a US$5 one-time introductory suggestion. No price was set. No project license was selected on the developer's behalf.

## 14. What to improve next

First collect more synthetic or consented, anonymized examples with human-labeled skills, true denials, equivalent tool names and required versus optional evidence. Measure precision and recall for those labels. Evaluate the quality of recommendations separately by tracing every factual claim back to a source sentence.

Then test representative host extraction on multi-column resumes, tables and scans. Add vocabulary in response to observed misses. Consider a versioned interface and a comparison study before changing weights. Different writing styles, sparse text, ambiguous acronyms, job alternatives and languages outside the English vocabulary remain important limitations. A score should never be used to screen people.

For the next learning session, use [LEARNING_GUIDE.md](LEARNING_GUIDE.md). A useful first challenge is to explain why adding one more job changes a rank but leaves the earlier pair's score unchanged.
