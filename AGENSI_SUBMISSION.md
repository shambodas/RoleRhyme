# Upload Resume Scorer to Agensi

**Choose one file in this folder**  
[resume-scorer-agent-skill-v1.1.0.zip](resume-scorer-agent-skill-v1.1.0.zip)

For an existing listing, upload version 1.1.0 as an update in Creator Studio. See the [occupation coverage notes](development/OCCUPATION_COVERAGE.md).

The ZIP already contains the complete skill. You do not need a GitHub repository, Flask server, separate hosting, or API key for scoring. Keep this checklist and [the listing draft](development/MARKETPLACE_LISTING.md) open while filling out the form. Both are for you.

## 1. Check the package

Agensi uses one `SKILL.md` to identify a single skill. The [packaging guide](https://www.agensi.io/docs/packaging) permits the enclosing folder. This release contains seven text files.

```text
resume-scorer/
├── SKILL.md
├── scripts/resume_scorer.py
├── references/scoring_methodology.md
├── references/skill_matching_rules.md
├── references/limitations.md
├── templates/analysis_report.md
└── templates/multiple_jobs_report.md
```

Leave the ZIP intact. Keep real resumes, sample files, tests, developer reports and the listing draft outside it. The supplied script runs independently using Python 3.10+ and the standard library. [Agensi delivers the script to a connected agent](https://www.agensi.io/docs/how-agents-load-skills), which runs a temporary copy in the buyer's session.

## 2. Prepare your creator profile

Follow the [creator quickstart](https://www.agensi.io/docs/creator-quickstart). Sign in, enable **Creator Mode** under **Dashboard → Settings**, and complete your profile. Connect a payout method if choosing a paid listing. Review your rights to distribute the work before selling. The original repository did not contain an explicit project license.

## 3. Submit the listing

Go to [Agensi's submission form](https://www.agensi.io/dashboard/submit). Upload the ZIP above. Use the [listing draft](development/MARKETPLACE_LISTING.md) to fill these fields. The website may suggest text. Verify it against the actual product.

| Portal field | What to enter |
|---|---|
| Name | Resume Match and Skill Gap Coach Across Occupations. Check availability in the portal. |
| Summary | Copy the one-sentence summary near the top of the draft. |
| What it does | Copy the five action bullets as separate entries. |
| Description | Copy the **About this skill** section through **Known limitations**. |
| Who it's for and See it in action | Use the audience examples and full synthetic session from the draft. |
| Category and tags | Suggested first category is Productivity. Use tags from the creator notes at the end of the draft. |
| Compatibility and Requires | Python 3.10 or newer. Host agent capable of running Python with stdin and stdout. Host text extraction is optional for attachments. |
| Permissions | Review the detected permissions. The host reads user-provided documents and runs a temporary script. The scorer needs no network, API credential, external service or paid Agensi tool. |
| Price | Choose free or a paid model. The suggested US$5 one-time price has not been configured. |

Keep external links, private data and the creator-only notes out of public listing text. Review the desktop and mobile previews, then select **Submit** when satisfied. See the [website form requirements](https://www.agensi.io/docs/submit-on-the-website) and [pricing options](https://www.agensi.io/docs/pricing-your-skill).

## 4. Follow the review

Agensi puts a submitted listing into **Pending**. New submissions go through security checks, AI review and human approval. Allow up to 48 hours. If rejected, check the dashboard for the reason and follow the resubmission instructions. See [review and approval](https://www.agensi.io/docs/review-and-approval).

Once **Live**, ask a connected agent to use the skill with the [synthetic resume](examples/sample_resume.txt) and [backend job](examples/sample_job_description.txt). With the supplied text unchanged, version 1.1.0 should report **47.3% overall** and **62.5% skill coverage**. Compare with the [reference JSON](examples/sample_output.json).

## 5. Test or rebuild later

Open PowerShell in the project folder. The first command runs the sample and the other two check the existing ZIP.

```powershell
python -B development/demo.py
python -B development/package_validator.py
python -B development/verify_release.py
```

If you edit the skill, test the change, rebuild the archive and verify it again.

```powershell
python -B -m unittest discover -s development/tests -v
python -B development/package_builder.py
python -B development/verify_release.py
```

The builder writes the versioned ZIP beside this guide. For a later release, update the version references in the code, documentation, examples and archive name together. Use **Creator Studio → Skills** to [upload an update](https://www.agensi.io/docs/updates) with a higher version. The current approved version remains available during review.

## GitHub and privacy

Use this directory as the project root if you choose to create a repository. A private repository keeps the commercial source private. Put personal test files under `private/` and review what Git will include before pushing. The ignore rules prevent ordinary staging of new files in that folder. Publishing the repository would make the code and package visible to anyone with access.

Public documentation checked on 19 December 2026. Local validation is separate from Agensi approval.
