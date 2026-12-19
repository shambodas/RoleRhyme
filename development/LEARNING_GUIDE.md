# Learn Agent Skills by taking Resume Scorer apart

**For Shambo Das · ECE, Python, ML and backend development**

Start with a result you can measure. Run `python -B development/demo.py` from the project root. Keep the resulting JSON open next to [the report it supports](../examples/sample_report.md). The goal is to be able to explain where every number and every sentence came from.

For the exercises, use a **separate practice copy** of the source. Keep the release folder unchanged. Use synthetic data. After any code change run `python -B -m unittest discover -s development/tests -v`. Record a prediction, the observed output and one explanation for any difference.

Paths below start at the project root. “Engine” means `resume-scorer/scripts/resume_scorer.py`. “Original” means your separate Resume vs Job Description Match Scorer folder.

## Module 1 · Understand the original project

**Learn and why.** Trace a result backward through the original app. This helps you recognize which code performs a calculation and which code merely transports or displays it.

**Study.** Read `development/ORIGINAL_PROJECT_AUDIT.md`. In the original, start with `renderResults` in `frontend/index.html`, then `analyze_route` in `app.py`, `analyze` in `src/scorer.py` and `compare_skills` in `src/skill_extractor.py`.

**Theory.** HTTP request and response, transformation pipeline, intersection of sets and weighted averages.

**Exercise.** Find the “Soft skills” example in `development/compare_original.py`. Circle every JD skill the old engine includes. Reproduce the denominator on paper.

**Implement.** Write a small independent function that prints a set intersection and two differences. Call it with and without the soft skills.

**Check yourself.** Why did the score change when the text did not? Where does the original 50-character limit apply?

## Module 2 · Understand what an Agent Skill is

**Learn and why.** A skill gives an existing agent a repeatable procedure, reference material and optional executable tools. You can change the task procedure without training a model.

**Study.** Compare `resume-scorer/SKILL.md`, the engine's `main` and `examples/sample_report.md`.

**Theory.** Task selection, loading instructions when needed, capability boundaries and separation of responsibilities.

**Exercise.** Highlight the sentences in the report that can be copied directly from JSON. Underline those that require reading the resume and the job.

**Implement.** Draft a short practice skill that uses the same engine but produces a one-paragraph explanation for a student. Retain the no-score failure path.

**Check yourself.** Can Python decide whether a bullet is truthful from a term count alone? What would the user lose with an engine-only product?

## Module 3 · Script, tool, agent, skill and MCP

**Learn and why.** Identify which layer owns a failure so you know where to debug it.

| Concept | Here | What it does |
|---|---|---|
| Script | `resume_scorer.py` | Runs fixed code in a Python process. |
| Tool | Host's process runner | Gives the agent a defined way to invoke code. |
| Agent | Existing assistant with tools | Decides what to request, invokes tools and interprets results. |
| Skill | `resume-scorer/` | Provides the task instructions, script and supporting text. |
| Model Context Protocol (MCP) | Agensi's delivery connection | Lets a compatible host call the marketplace's tools to obtain skill content. |

**Study.** Follow `run_engine` in `development/demo.py` and `main` in the engine. Compare them with [Agensi's loading procedure](https://www.agensi.io/docs/how-agents-load-skills).

**Theory.** Process boundaries, protocol versus implementation and how a caller differs from the function it calls.

**Exercise.** Draw two separate arrows. One retrieves a script from Agensi. The other sends text to Python. Mark where the resume belongs.

**Implement.** Write a local function that calls `run_engine` with a synthetic dictionary and returns just the required gaps when successful.

**Check yourself.** Can the algorithm work without MCP? Does availability of an MCP connection imply that the host can execute Python?

## Module 4 · Read SKILL.md and YAML frontmatter

**Learn and why.** Teach the host when to select a skill and when to leave it alone. The short discovery description matters before the long instructions can help.

**Study.** Read the first four lines of `resume-scorer/SKILL.md`. Trace `check_files` in `development/package_validator.py`. Consult the [Agent Skills specification](https://agentskills.io/specification).

**Theory.** YAML keys and strings, directory-name constraints, Markdown bodies, relative references and progressive disclosure.

**Exercise.** Classify three requests. “Compare my CV with this job” activates it. “Screen twenty candidates” is excluded. “Explain TF-IDF” can be answered without activating a resume workflow.

**Implement.** In your practice copy, break a template path. Run `test_frontmatter_and_links` using the test discovery command and repair it. Then try a clearer description.

**Check yourself.** Why are a marketplace title and a skill identifier different? What can the local validator prove about activation?

## Module 5 · Refactor a backend into a standalone engine

**Learn and why.** Separate transport, processing and presentation. Code tied to project imports can fail when a buyer's agent runs one temporary file.

**Study.** Compare original `compute_tfidf_similarity` and `extract_skills` with `entries`, `extract`, `parse` and `cosine` in the engine.

**Theory.** Pure functions, dataclasses, counters, normalization and dependency boundaries. Think of each processing step as a stage whose output you can measure independently.

**Exercise.** Trace `C++, JS, ML and K8s` from tokens to aliases to canonical terms. Explain why the order of punctuation removal matters.

**Implement.** Add `I2S` and one plausible alternate spelling in `CATALOG`. Write a positive test and a negative test using a longer identifier.

**Check yourself.** Why use longest-match-first? What would fail if the script read a separate JSON catalog by relative path?

## Module 6 · Design machine-readable inputs and outputs

**Learn and why.** A stable interface keeps tool callers from guessing at free-form output.

**Study.** Read `check_depth`, `unique_object`, `analyze` and `main` alongside `resume-scorer/references/scoring_methodology.md` and `development/tests/test_interface.py`.

**Theory.** UTF-8, serialization, typed fields, stdin, stdout, exit codes and the difference between zero and missing data.

**Exercise.** Send a valid single request. Replace `jd` with an empty string and then try a job without any known technical skills. Compare the three outcomes.

**Implement.** Add an automated check for a job description containing quotation marks, Windows-style paths and square brackets. Pass it as JSON data.

**Check yourself.** Why reject a request with both `jd` and `jobs`? What should a dashboard display for a null denominator?

## Module 7 · Understand agent orchestration

**Learn and why.** Decide what the agent should do when it has insufficient information or cannot run a tool.

**Study.** Follow the error section of `resume-scorer/SKILL.md`, `run_engine` in `development/demo.py`, `analyze` in the engine and `resume-scorer/templates/multiple_jobs_report.md`.

**Theory.** Task state, input readiness, branching, timeouts, fail-closed behavior and stable identifiers.

**Exercise.** Role-play a missing resume, unreadable PDF, two valid jobs and a blocked runner. Write one appropriate response for each.

**Implement.** Build a tiny practice adapter that maps two role names to `job_index` after sorting. Reverse their input order and test the mapping.

**Check yourself.** Why can matching a title to the row number after sorting give the wrong report? When must the agent stop before showing a number?

## Module 8 · Combine deterministic ML with LLM reasoning

**Learn and why.** Keep numerical work reproducible while letting the assistant reason about context and truthful edits.

**Study.** Inspect `cosine`, `coverage`, `compare`, `examples/sample_output.json` and `examples/sample_report.md`.

**Theory.** Raw term counts, document frequency, logarithmic weights, dot products, vector norms and lexical versus semantic evidence. This resembles comparing the directions of two signals after feature weighting.

**Exercise.** For “Python SQL” versus “Python Docker”, list five distinct features including both bigrams. Only Python overlaps. Use the worked example in the development report to verify 20.2% text similarity and 32.1% overall.

**Implement.** Add a test that repeats one technology. Check which component can change and which stays constant.

**Check yourself.** Why can identical technical coverage coexist with different overall scores? Why must an agent ask before claiming a REST API?

## Module 9 · Secure the data flow and handle errors

**Learn and why.** A resume may contain private details, accidental noise or commands aimed at the assistant. A safe tool boundary must work even when the text is hostile.

**Study.** Inspect `parse`, `check_depth` and `main`, then `test_isolated_script_and_inert_injection` and `test_host_missing_permission_or_timeout`.

**Theory.** Trust boundaries, data minimization, least privilege, bounding resource use and generic failure messages.

**Exercise.** Give the scorer a synthetic marker in an invalid request. Inspect stdout, stderr and the temporary directory. Look for what the script actually returns.

**Implement.** Add a case for a redacted resume with an email-looking string in a contact line. Check that the result contains no address and the contact line has no scoring effect.

**Check yourself.** Why is a pipe safer than inserting text into shell code? Can an offline script guarantee that the chat provider stores nothing?

## Module 10 · Test the complete skill

**Learn and why.** Test the engine, the process interface and the agent's decisions separately so a plausible report cannot hide a broken calculation.

**Study.** Run `development/tests/test_scoring.py` through discovery. Read `test_forward_scenario`, `test_deterministic_bounds_and_partition`, `development/compare_original.py` and `development/TEST_REPORT.md`.

**Theory.** Unit tests, integration tests, fixed regression examples, repeatability, invariants and behavior evaluation.

**Exercise.** Predict how “I have no experience with AWS” should affect technical credit. Compare it with “I have used AWS”. Inspect both the percentage and the review flags.

**Implement.** Add one mixed statement the current rule struggles with. Write down the desired behavior and the risk of changing it. Implement a narrow correction and rerun the entire suite.

**Check yourself.** Which cases establish mathematical agreement? Which would require a labeled dataset and human judgment?

## Module 11 · Package for distribution

**Learn and why.** Verify the file a buyer receives. Development tools and draft content should stay out of the marketplace ZIP.

**Study.** Follow `build`, `source_files`, `validate` and `verify` in the three release scripts under `development/`. Check [Agensi's packaging page](https://www.agensi.io/docs/packaging).

**Theory.** Allowlisting, deterministic archive metadata, relative paths, file integrity and testing an extracted copy.

**Exercise.** Build a practice ZIP, list its seven members and identify the single entry point. Run `python -B development/verify_release.py`.

**Implement.** Extend `test_unlisted_members_rejected` with an unwanted developer note. Verify rejection and confirm that the original archive remains unchanged.

**Check yourself.** What does source identity tell you? What still requires a real marketplace review?

## Module 12 · Convert an ECE project independently

**Learn and why.** Apply the same design to a different useful task. A good first project is a passive RC low-pass filter calculator with an explanation of cutoff frequency.

**Study.** Reuse the structure of `development/ORIGINAL_PROJECT_AUDIT.md`, the engine's `analyze` and `main`, the two process and release test files and `development/MARKETPLACE_LISTING.md` as design references.

**Theory.** Define units, valid ranges, explicit assumptions, analytical results, uncertainty and a stable schema before writing agent instructions.

**Exercise.** Choose an existing calculator of yours. Mark which steps need user input, exact computation or interpretation. For the RC example, use positive resistance in ohms and capacitance in farads. Verify the ideal formula `1 / (2πRC)` by hand.

**Implement.** Create a different folder and an independent JSON script. Add a skill description, a missing-units question, an explanation template, a known-value test, invalid-input tests and an isolated ZIP test. Keep measurements separate from predictions.

**Check yourself.** Could a new host run just the script? Could a reviewer reproduce every displayed number? Would a beginner know what the assumptions exclude?

## How to use this guide with a tutor

Share this guide, the [development report](DEVELOPMENT_REPORT.md) and the relevant source files. Ask the tutor to teach one module at a time. A useful first prompt is “Start with the 47.3% sample. Ask me to trace each value to a function, let me predict what will change when I edit one term, then have me write a test before explaining the theory.” Keep private resumes out of the lesson.
