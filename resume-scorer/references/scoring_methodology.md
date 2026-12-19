# Reading the result

Each request is an independent resume plus one `jd` string or a `jobs` array of strings. No job title field is needed. The agent keeps display labels outside the process. One invalid item rejects the entire request.

## Response contract for 1.1.0

| Field | Meaning |
|---|---|
| `version`, `resume_skills`, `denied_skills`, `results` | Version string, credited resume mentions, mentions only in recognized denials, and ranked rows. |
| `job_index`, `rank` | One-based position in the original input, then placement by descending displayed overall score. Equal scores keep input order and share a rank, e.g. 1, 1, 3. |
| `text_similarity`, `overall_score` | Percentages, rounded to one decimal. |
| `weights.text`, `weights.skills` | Fractions applied to the returned components. |
| `skills.job`, `skills.matched`, `skills.missing`, `skills.extra` | All recognized job mentions, intersection, job-only and resume-only sets as sorted lists. |
| `skills.priority` | Object with `required`, `preferred` and `uncertain` arrays partitioning job mentions. |
| `skills.required_gaps`, `skills.review_context` | Missing required terms and job-relevant terms near possible negation or alternatives. Inspect the source before advising. |
| `skills.coverage` | Percentage of distinct recognized job skills mentioned in the resume, or null. |
| `keywords.matched`, `keywords.missing`, `keywords.coverage` | Equivalent overlap for a separate professional vocabulary. No additional weight. |

An unsuccessful request returns only `{"error":{"code":"invalid_input","message":"..."}}`, with a safe explanation. Other codes are `invalid_json` and `internal_error`. No partial rankings.

## How scoring works

Normalize Unicode with NFKC, remove common contact patterns, fold case, canonicalize aliases, and discard stopwords, standalone numbers and most unrecognized one-character words. For Chinese and Japanese text, the scorer keeps individual characters and adjacent pairs to capture some shared wording without spaces. Count unigrams and adjacent pairs inside each clause after filtering. A skill phrase such as Machine Learning becomes one canonical term. Pair features never span newlines or sentence breaks.

Keep the 500 most frequent features across the **pair**, breaking ties lexicographically. For each retained term, `df` is the number of documents containing it, either one or two. Each coordinate is `count × (1 + ln(3 / (1 + df)))`. Divide the dot product by the product of the two vector lengths and multiply by 100. If selection leaves a zero vector the similarity is zero. Text without usable features is rejected before selection.

Skill coverage equals `100 × matched distinct skills / distinct job skills`. Preferred and uncertain mentions count equally. Cue labels inform advice only. Keyword coverage uses the same fraction on recognized professional terms and stays diagnostic to avoid a third, overlapping weight.

Use the original blend `round(0.6 × text_similarity + 0.4 × skills.coverage, 1)` after rounding both percentages to one decimal with Python's round. If there are no recognized job skills, skill coverage is null and the overall value is the text percentage alone. A null keyword percentage likewise means no recognized keyword denominator.

Each job is fitted separately with the same resume. Adding another job leaves previous component scores unchanged. Different wording, post lengths, vocabulary and text-only weighting make ranking approximate.
