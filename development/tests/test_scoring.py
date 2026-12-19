"""Synthetic scoring tests including algebraic and catalogue-wide checks."""
from collections import Counter
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "resume-scorer" / "scripts"))
import resume_scorer as engine


def one(resume, jd):
    return engine.analyze({"resume": resume, "jd": jd})["results"][0]


class NumericalTests(unittest.TestCase):
    def test_identical(self):
        text = "Built Python ETL data pipelines with SQL and Docker."
        row = one(text, text)
        self.assertEqual((row["overall_score"], row["text_similarity"],
                          row["skills"]["coverage"]), (100, 100, 100))

    def test_partial_baseline(self):
        row = one("Python Docker SQL Linux PostgreSQL automation monitoring",
                  "Python Docker SQL AWS Kubernetes automation monitoring")
        self.assertEqual(row["text_similarity"], 44.8)
        self.assertEqual(row["skills"]["coverage"], 60)
        self.assertEqual(row["overall_score"], 50.9)

    def test_disjoint(self):
        row = one("Watercolor murals and illustration", "Python Kubernetes SQL")
        self.assertEqual(row["overall_score"], 0.0)
        self.assertEqual(row["skills"]["matched"], [])

    def test_manual_tfidf(self):
        # Three features per side, one shared, two unique. IDF(unique) = 1.405465...
        self.assertEqual(one("alpha beta", "alpha gamma")["text_similarity"], 20.2)

    def test_frequency_tie_and_empty_norm(self):
        left = Counter({(f"a{i:03}",): 1 for i in range(500)})
        right = Counter({("zeta",): 1})
        self.assertEqual(engine.cosine(left, right), 0.0)
        self.assertEqual(engine.cosine(Counter(), Counter()), 0.0)

    def test_no_denominator(self):
        text = "Maintaining fixtures calibrating sensors"
        row = one(text, text)
        self.assertEqual(row["overall_score"], 100.0)
        self.assertEqual(row["weights"], {"text": 1.0, "skills": 0.0})
        self.assertIsNone(row["skills"]["coverage"])
        self.assertIsNone(row["keywords"]["coverage"])

    def test_technical_only(self):
        row = one("teamwork communication Python", "Python SQL teamwork communication")
        self.assertEqual(row["skills"]["coverage"], 50.0)
        self.assertEqual(row["skills"]["missing"], ["SQL"])

    def test_repeated_skills_and_topics(self):
        row = one("JS JS JavaScript monitoring", "JavaScript JS Java monitoring monitoring latency")
        self.assertEqual(row["skills"]["coverage"], 50.0)
        self.assertEqual(row["keywords"]["coverage"], 50.0)

    def test_full_keyword_membership(self):
        row = one("data quality " + " ".join(f"signal{i}" for i in range(1200)),
                  "We need data quality, monitoring and unit testing for our team")
        self.assertEqual(row["keywords"], {"matched": ["data quality"],
                         "missing": ["monitoring", "unit testing"], "coverage": 33.3})

    def test_max_length(self):
        text = "Java " * 10000
        self.assertEqual(one(text, text)["overall_score"], 100)

    def test_deterministic_bounds_and_partition(self):
        rand = random.Random(924)
        pool = "React Python SQL Java K8s data JS monitoring CI/CD analytics FPGA".split()
        for _ in range(120):
            resume, jd = (" ".join(rand.choices(pool, k=rand.randint(1, 65))) for _ in range(2))
            row = one(resume, jd)
            self.assertEqual(row, one(resume, jd))
            skills = row["skills"]
            self.assertEqual(sorted(skills["matched"] + skills["missing"]), skills["job"])
            self.assertEqual(sorted(sum(skills["priority"].values(), [])), skills["job"])
            for value in (row["text_similarity"], row["overall_score"], skills["coverage"],
                          row["keywords"]["coverage"]):
                if value is not None:
                    self.assertTrue(0 <= value <= 100)

    def test_generated_example(self):
        folder = ROOT / "examples"
        def read(file):
            return (folder / file).read_text(encoding="utf-8")
        result = engine.analyze(dict(resume=read("sample_resume.txt"),
                                     jd=read("sample_job_description.txt")))
        self.assertEqual(result, json.loads(read("sample_output.json")))
        self.assertEqual(result["results"][0]["skills"]["required_gaps"], ["AWS", "REST API"])


class RecognitionTests(unittest.TestCase):
    def test_aliases(self):
        row = one("JS ML NLP Postgres K8s", "JavaScript Machine Learning Natural Language Processing PostgreSQL Kubernetes")
        self.assertEqual(row["overall_score"], 100.0)
        self.assertEqual(len(row["skills"]["matched"]), 5)

    def test_catalog_spelling_round_trips(self):
        for entry in engine.entries(engine.CATALOG):
            for alias in entry.split("|"):
                with self.subTest(alias=alias):
                    self.assertEqual(list(engine.parse(alias, "resume").skills), [entry.split("|")[0]])

    def test_topic_round_trips(self):
        for topic in engine.KEYWORDS.values():
            self.assertIn(topic, engine.parse(topic, "job").topics)

    def test_java_javascript_substrings(self):
        row = one("JavaScript coffee javascripted Scala MySQL", "Java C SQL")
        self.assertEqual(row["skills"]["matched"], [])
        self.assertEqual(row["skills"]["missing"], ["C", "Java", "SQL"])

    def test_ambiguous_terms_in_business_prose(self):
        self.assertFalse(engine.parse("R&D and C-suite teams go to market", "resume").skills)

    def test_c_variants(self):
        for language in ("C", "C++", "C#"):
            self.assertEqual(one(language, "C, C++ and C#")["skills"]["matched"], [language])
        self.assertEqual(one("C++17", "C++")["skills"]["coverage"], 100)

    def test_case_and_symbols(self):
        text = "c++, c#/.NeT, nOdE.Js (reaCT.js) CI / CD, REST APIs, AWS SQL Machine-Learning."
        self.assertEqual(set(engine.parse(text, "resume").skills), {
            "C++", "C#", ".NET", "Node.js", "React", "CI/CD", "REST API", "AWS", "SQL", "Machine Learning"})

    def test_unicode(self):
        row = one("Ｐｙｔｈｏｎ résumé Καλημέρα 数据", "Python re\u0301sume\u0301 Καλημέρα 数据")
        self.assertEqual(row["overall_score"], 100)

    def test_private_lines_and_contact_patterns(self):
        resume = "Name: Test\nAge: 98\nGender: female\nPython https://example.invalid/AWS sql@example.invalid"
        self.assertEqual(one(resume, "Python")["overall_score"], 100)

    def test_priority_headings(self):
        row = one("Git", "Must-have skills:\n• Python\n- Git\nNice-to-haves:\nSQL\nResponsibilities\nUse AWS")
        self.assertEqual(row["skills"]["priority"], {
            "required": ["Git", "Python"], "preferred": ["SQL"], "uncertain": ["AWS"]})
        self.assertEqual(row["skills"]["required_gaps"], ["Python"])

    def test_conflict_and_negated_job(self):
        row = one("Java", "AWS required. AWS preferred. Docker is not required. Java or SQL required.")
        self.assertEqual(row["skills"]["priority"]["uncertain"], ["AWS", "Docker"])
        self.assertEqual(row["skills"]["review_context"], ["Docker", "Java", "SQL"])

    def test_denied_skills(self):
        for clause in ("I have no experience with AWS", "I have never used AWS",
                       "No prior knowledge of AWS", "I haven't used AWS"):
            data = engine.analyze({"resume": "Python. " + clause, "jd": "Required: AWS and Python"})
            self.assertEqual(data["denied_skills"], ["AWS"])
            self.assertEqual(data["results"][0]["skills"]["coverage"], 50.0)
            self.assertEqual(data["results"][0]["skills"]["review_context"], ["AWS"])

    def test_denial_with_separate_evidence(self):
        row = one("Never used AWS before graduation. Now using AWS.", "AWS")
        self.assertEqual(row["skills"]["matched"], ["AWS"])
        self.assertEqual(row["skills"]["review_context"], ["AWS"])

    def test_phrase_boundaries(self):
        for text in ("machine, learning", "machine. Learning", "machine\nlearning"):
            self.assertFalse(engine.parse(text, "resume").skills)


class BatchTests(unittest.TestCase):
    def test_competition_ranks_and_standalone_agreement(self):
        jobs = ["Docker", "Python", "Python", "Python SQL"]
        rows = engine.analyze({"resume": "Python", "jobs": jobs})["results"]
        self.assertEqual([row["job_index"] for row in rows], [2, 3, 4, 1])
        self.assertEqual([row["rank"] for row in rows], [1, 1, 3, 4])
        for row in rows:
            single = one("Python", jobs[row["job_index"] - 1])
            for key in ("skills", "text_similarity", "keywords", "overall_score", "weights"):
                self.assertEqual(single[key], row[key])

    def test_max_jobs(self):
        data = engine.analyze({"resume": "C", "jobs": ["C++"] * 10})
        self.assertEqual(len(data["results"]), 10)

    def test_forward_scenario(self):
        resume = ("Built Python data pipelines with Postgres. Used Docker for automated testing. "
                  "I have no experience with AWS.")
        jobs = ["Required skills: AWS and Kubernetes. Preferred: Docker. Responsibilities include monitoring and incident response.",
                "Required skills: Python and PostgreSQL. Preferred: Docker and Airflow. Responsibilities include data pipelines and automated testing."]
        first, second = engine.analyze(dict(resume=resume, jobs=jobs))["results"]
        self.assertEqual((first["job_index"], first["skills"]["coverage"]), (2, 75))
        self.assertEqual(second["skills"]["coverage"], 33.3)
        self.assertEqual(second["skills"]["required_gaps"], ["AWS", "Kubernetes"])
