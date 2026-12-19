# RoleRhyme 1.1.0 · Occupation coverage

The web app and the Agensi ZIP run the same Python engine. No occupation selector is needed to score a job. Only the text supplied by the job seeker determines the match. The 16 sample occupations in the web app illustrate how it works.

## Why these examples

[LinkedIn’s 2026 hiring data](https://news.linkedin.com/2026/linkedin-data-shows-where-opportunity-is-emerging-as-work-changes) identified AI engineering as a fast-growing occupation across multiple economies. The [World Economic Forum’s global jobs outlook](https://www.weforum.org/publications/the-future-of-jobs-report-2025/in-full/2-jobs-outlook/) distinguishes percentage growth from the number of jobs expected to be added by 2030. This motivated examples in AI, security and renewables alongside care, education, delivery, farming, construction, sales and food service. These sources informed test selection only. No occupation receives a score bonus.

## Vocabulary and limits

This service uses the [ESCO classification](https://esco.ec.europa.eu/en/use-esco/download) of the European Commission. The vocabulary is an adaptation of selected English ESCO v1.2.1 skill and knowledge labels, combined with a separate curated vocabulary. See the [reuse conditions](https://esco.ec.europa.eu/en/about-esco/faq).

The release contains 12,298 distinct labels and 77,943 normalized lookup keys. This is a count of skills and knowledge concepts, not occupations. The import excludes ambiguous single words, long phrases, duplicate aliases and terms that compete with curated entries. It retains 11,382 ESCO labels. The engine also handles common past-tense lead verbs in otherwise exact task phrases. A recognized skill never implies a valid license, qualification or level of proficiency.

The overall score still combines 60% text similarity and 40% skill coverage. With no recognized job skills, text similarity carries the entire score. Other scripts receive basic Unicode handling, including preserved vowel marks and character pairs for Chinese and Japanese. The vocabulary and requirement cues work best in English. No translation is performed. Users can check specific wording in the web report for a selected job. That local check neither affects the score nor appears in the export.

## Rebuild and verify

The committed engine includes the lookup data. Normal builds and scoring require no ESCO download. To refresh the vocabulary, use the [pinned copy of the English ESCO CSV archive](https://github.com/tim0huj/myjob/blob/bafde9bac1c5f0520c476e4be34cc71f7e321856/sources/esco-v1.2.1-en-csv.zip). The generator checks the archive digest, reads only the skills CSV and verifies 13,939 distinct source identifiers. The identifiers, preferred labels and alternatives were cross-checked against [a second copy](https://github.com/GeoLykop/AI-Powered-Internal-Mobility-and-Career-Pathing/blob/0a5953e52b6f5f618dfab9a32667f76d64ba6fc4/data/raw/skills_en.csv).

Run these commands from the project directory. The first command is needed only to regenerate the embedded ESCO block.

```powershell
python -B development/build_lexicon.py "path/to/esco-v1.2.1-en-csv.zip"
python -B development/package_builder.py
python -B development/verify_release.py
python -B -m unittest discover -s development/tests
npm.cmd run build
npm.cmd test
```

After deployment, run `npm.cmd test -- --live`. The browser tests use synthetic files and verify reference results, file extraction, job switching, the occupation picker, phrase checks and network requests.

The [Agensi packaging guide](https://www.agensi.io/docs/packaging) excludes static lookup data from its script logic guideline. The validator counts the UTF-8 script size excluding only the contents of four named string literals. It checks the entire syntax tree, and all data still counts toward the archive budget. The new ZIP must be submitted as an update to change an existing Agensi listing.
