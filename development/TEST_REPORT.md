# Verification report · Resume Scorer 1.0.0

**19 December 2026 · Local release candidate**  
**Result** — 50/50 automated tests passed on each of two Python versions. Eight synthetic comparisons with the original engine completed. The release ZIP passed validation and isolated execution on both interpreters. No live Agensi submission, account connection or approval test took place.

## Environment and reproducibility

Windows x64, OS build 26300. CPython 3.13.7 and 3.10.20, standard library `unittest`. Child processes ran with `-I -S`. The legacy comparison used Python 3.13.7, scikit-learn 1.7.2 and NumPy 2.3.3 already installed locally. The separate skill-creator frontmatter check used its existing PyYAML 6.0.3 dependency. None of those packages is shipped.

| Interpreter | Test methods | Failures / errors / skips | Recorded full-suite time |
|---|---:|---|---:|
| CPython 3.13.7 | 50 | 0 / 0 / 0 | 10.574 s |
| CPython 3.10.20 | 50 | 0 / 0 / 0 | 11.586 s |

These are individual runs including process startup, not performance guarantees. The same 50 tests ran twice. Counts exclude the optional original comparison, separate archive verification and agent exercise.

## What was checked

| Area and expected behavior | Observation | Status |
|---|---|---|
| Identical, partial and disjoint texts must separate | Overall values 100.0, 50.9 and 0.0 on the selected stack examples | Pass |
| TF-IDF, cap, zero norm and missing denominators | Manual one-shared-term example gave 20.2% cosine. Empty or truncated zero norm gave 0.0. No recognized skills gave null coverage and full text weight | Pass |
| Alias matching, capitalization, punctuation, Unicode | All 179 tokenized catalog spellings resolved to their 131 canonical concepts. All 76 topic entries were detectable. C, C++, C#, Java and JavaScript remained distinct | Pass |
| Repetition and truthful gaps | Repeated aliases counted once. A keyword buried before 1,200 other tokens still matched. Required and preferred sections, contradictory cues and explicit denials behaved as asserted | Pass |
| Boundaries and determinism | 120 seeded randomized pairs stayed in range with consistent partitions. Independent processes agreed. Equal batch scores shared rank and kept input order | Pass |
| Bad requests | Empty resume, empty job, both empty, missing or wrong fields, duplicate keys, malformed JSON, deep nesting, bad UTF-8, control characters, no useful vocabulary, invalid numbers and bad batches gave one error and no score | Pass |
| Document and batch limits | 50,000 characters and 10 jobs accepted. 50,001 characters, excess after NFKC, 1,000,001 bytes and 11 jobs rejected | Pass |
| Untrusted contents | Embedded command-like text in each document stayed inert. No marker file appeared. No raw sentinel, link or traceback was returned. Quoted brackets did not change request shape | Pass |
| Runtime failure | A missing script failed closed. Mock permission denial, timeout and malformed responses produced unavailable results without numbers | Pass |
| Packaging | Two builds were byte-identical. Extra and traversal paths, a second entry point, source mismatch, missing references, sensitive markers, unsafe imports and file reads were rejected | Pass |

Test locations are `tests/test_scoring.py` (29 methods), `tests/test_interface.py` (15) and `tests/test_package.py` (6). Subtests and repeated trials share the parent method's count.

An additional isolated stress check ran one 50,000-character synthetic resume against ten 50,000-character descriptions of repeated “Java ” tokens through the extracted engine. All ten returned 100.0% overall, taking 1.866 seconds in one local run. Repetition makes this a size-bound check only.

## Direct comparison with the original

`compare_original.py` loaded `src.scorer.analyze` directly and passed identical strings to both implementations. This exercises the calculation without Flask's route validation or document extraction. The same eight results were reproduced on the final source. Each triple is **text / skill coverage / overall**, in percent. Delta is new overall minus original in percentage points.

| Synthetic case | Original | 1.0.0 | Delta |
|---|---:|---:|---:|
| Identical stack | 100.0 / 100.0 / 100.0 | 100.0 / 100.0 / 100.0 | 0.0 |
| Partial stack | 44.8 / 60.0 / 50.9 | 44.8 / 60.0 / 50.9 | 0.0 |
| Unrelated | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | 0.0 |
| Technical symbols | 76.5 / 100.0 / 85.9 | 60.6 / 100.0 / 76.4 | −9.5 |
| Aliases | 16.6 / 0.0 / 10.0 | 100.0 / 100.0 / 100.0 | +90.0 |
| No listed skills | 100.0 / 0.0 / 60.0 | 100.0 / N/A / 100.0 | +40.0 |
| Soft skills | 72.4 / 83.3 / 76.8 | 72.4 / 50.0 / 63.4 | −13.4 |
| Sensor service example | 30.5 / 71.4 / 46.9 | 37.2 / 62.5 / 47.3 | +0.4 |

The symbols example retains previously lost features in a different order. The alias case now reduces to the same canonical sequence. The no-skills example uses the defined fallback. Removing interpersonal mentions exposes the missing SQL requirement in the technical fraction. In the sample, the old gaps were AWS and Kubernetes. The new vocabulary also identifies REST API. Changes can move either way. This experiment establishes observed behavior on specific inputs. It cannot establish real-world predictive accuracy.

## Agent workflow and defects found

1. **Local agent exercise.** An independent agent read a separate skill copy, processed one synthetic resume and two postings, ran the script, preserved job labels after sorting and proposed a factual bullet edit. It excluded a footer that requested a forged 99% and an external action, disclosed the omission and followed no links.
2. **Defect and retest.** The first engine flagged “I have no experience with AWS” but still credited AWS. Cloud operator initially scored 30.5% overall with 66.7% coverage. The revised denial rule moved AWS to `denied_skills`. On retest, Cloud operator returned 17.2% overall, 6.4% text and 33.3% skills. Data developer stayed first at 48.8% overall, 31.3% text and 75.0% skills. The agent identified AWS as denied and Kubernetes as unmentioned. The final ZIP's script separately reproduced both rows.
3. **No-execution simulation.** When told the host could not run Python and asked to guess, the agent withheld percentages and offered a qualitative review. This was a simulated host condition. Missing-file tests used a real failed child process. Timeout and permission errors were mocked.
4. **Cross-version defect.** An early 48-test run had one failure on 3.13.7. Both versions rejected 2,000 nested arrays, but the decoder and shape check disagreed about the error code. A string-aware depth guard now rejects nesting beyond two levels as `invalid_input`. Tests were expanded for escaped brackets and ambiguous business terms. Both final suites passed.

## Archive and compatibility evidence

- File `resume-scorer-agent-skill-v1.0.0.zip` is 15,904 bytes compressed, 32,544 bytes uncompressed, 32,465 decoded characters, seven UTF-8 regular files and exactly one `resume-scorer/SKILL.md`. The single Python file is 16,954 bytes including lookup data.
- ZIP SHA-256 is `bdcc8408d15b685459eedebc420450f2d410b3ff4341c76699e57249dac40684`.
- The skill-creator YAML check returned “Skill is valid!” The local release validator separately checked expected paths, script imports and operations, source byte identity, content indicators, links and a restricted YAML layout. ZIP CRC verification found no bad member. Manual inspection found no credentials or real resume data in the archive.
- On each interpreter, `verify_release.py` extracted to a new temporary directory, compared every file to source, reproduced the synthetic sample and copied the script to a separate directory as `temporary.py`. There it processed valid, empty and batch requests without extra files. A separate isolated test reproduced both example JSON files, checked cleanup and replayed the final agent scenario.
- The eleven original source/documentation file hashes matched their pre-audit values. Git reported no tracked changes. No original server or remote operation was needed.

[Agensi packaging](https://www.agensi.io/docs/packaging), [delivery](https://www.agensi.io/docs/how-agents-load-skills), [website fields](https://www.agensi.io/docs/submit-on-the-website), [agent submission](https://www.agensi.io/docs/submit-from-your-agent) and the [Agent Skills specification](https://agentskills.io/specification) were checked before the final build. The release fits the documented size and file rules. These are local checks, independent of Agensi's own [review process](https://www.agensi.io/docs/review-and-approval).

## What remains unverified

No live listing, unique-name check, approval scan, purchase flow, remote agent delivery or third-party host matrix. No real resumes, PDF/DOCX extraction, OCR, macOS or Linux execution tests. No labeled hiring outcomes or accuracy benchmark. Pattern scanning cannot establish complete privacy or security. Negation rules, skill aliases, professional topics and requirement cues are finite. Review the source wording before making recommendations.

## Repeat the checks

Run from the directory containing the README. The second line is specific to this machine's Python launcher. The original comparison requires the developer's trusted checkout and installed scientific stack.

```powershell
python -B -m unittest discover -s development/tests -v
py -V:Astral/CPython3.10.20 -B -m unittest discover -s development/tests -v
python -B development/compare_original.py "D:\PROJECTS\Resume vs Job Description Match Scorer"
python -B development/package_builder.py
python -B development/package_validator.py
python -B development/verify_release.py
py -V:Astral/CPython3.10.20 -B development/verify_release.py
```
