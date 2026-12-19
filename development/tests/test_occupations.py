"""Exercise cross-industry matching in the same standalone scorer shipped to the web."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "resume-scorer/scripts"))
import resume_scorer as engine


def compare(resume, post):
    return engine.analyze({"resume": resume, "jd": post})["results"][0]


class OccupationTests(unittest.TestCase):
    def test_examples_have_useful_matches_and_gaps(self):
        examples = json.loads((ROOT / "web/examples.json").read_text(encoding="utf-8"))
        self.assertEqual(len({example["title"] for example in examples}), 15)
        for example in examples:
            with self.subTest(job=example["title"]):
                row = compare(example["resume"], example["job"])
                self.assertGreaterEqual(len(row["skills"]["matched"]), 2)
                self.assertTrue(row["skills"]["missing"])
                self.assertGreater(row["overall_score"], 0)
                self.assertLess(row["overall_score"], 100)

    def test_across_professions(self):
        for resume, post in [
            ("Managed accounts payable and bank reconciliations", "accounts payable, bank reconciliation"),
            ("BLS and electronic health record", "Basic life support and EHR"),
            ("Generated leads through cold calls", "Lead generation and cold calling"),
            ("Prepared lesson plans and assessed students", "Lesson planning and student assessment"),
            ("Fixed equipment and installed solar panels", "Solar panel installation"),
            ("Defensive driving and planned routes", "Route planning and defensive driving"),
            ("POS and handled cash", "cash handling and point of sale"),
            ("HACCP and food prep", "Food preparation and HACCP"),
            ("Litigation and drafted contracts", "Contract drafting and litigation"),
            ("Soil analysis and crop rotation", "Soil testing, crop rotation"),
            ("Search engine optimisation and GA4", "SEO and Google Analytics"),
            ("Managed inventory", "Inventory control"),
            ("Figma and Photoshop", "Adobe Photoshop and Figma"),
            ("RAG and LLMs", "Retrieval augmented generation and large language models"),
            ("Repaired musical instruments", "repair musical instruments"),
            ("Refurbish antique clocks", "restore antique clocks"),
            ("Pruned plants", "prune plants"),
        ]:
            with self.subTest(post=post):
                self.assertEqual(compare(resume, post)["skills"]["coverage"], 100)

    def test_priorities_and_explicit_denial(self):
        row = compare("CPR. Not certified in BLS.",
                      "Required certifications:\nCPR, basic life support\nPreferred: patient assessment")
        self.assertEqual(row["skills"]["matched"], ["CPR"])
        self.assertEqual(row["skills"]["required_gaps"], ["BLS"])
        self.assertIn("BLS", row["skills"]["review_context"])
        self.assertEqual(row["skills"]["priority"]["preferred"], ["Patient assessment"])

    def test_unlisted_skills_do_not_create_false_credentials(self):
        row = compare("Custom XZ certificate", "Required: Guild endorsement QP-483")
        self.assertIsNone(row["skills"]["coverage"])
        self.assertEqual(row["weights"], {"text": 1.0, "skills": 0.0})
        self.assertNotIn("QP-483", json.dumps(row))

    def test_no_credit_for_unrelated_tech_terms(self):
        for prose in ["Excel at handling complaints", "Administer 5 ml", "vitamin C",
                      "Class C license", "React quickly", "Swift response"]:
            self.assertFalse(set(engine.parse(prose, "resume").skills) &
                             {"Excel","Machine Learning","C","React","Swift"})

    def test_non_latin_text_fallback(self):
        for text in ["कृषि प्रबंधन", "শিক্ষক প্রশিক্ষণ", "تصميم داخلي", "机械维修"]:
            self.assertEqual(compare(text, text)["overall_score"], 100)
        self.assertGreater(compare("机械维修", "机械维修经验")["text_similarity"], 0)

    def test_batch_does_not_infer_skill_requirements_from_titles(self):
        resume = "HVAC installation, electrical wiring and blueprint reading."
        jobs = ["Required: wound care, BLS", "Required: HVAC and reading blueprints",
                "Required: cash handling and POS"]
        results = engine.analyze({"resume":resume, "jobs":jobs})["results"]
        self.assertEqual(results[0]["job_index"], 2)
        self.assertEqual(results[0]["skills"]["coverage"], 100)
        self.assertEqual(results[-1]["skills"]["matched"], [])
        self.assertNotIn("BLS", compare(resume, "Registered nurse")["skills"]["job"])

    def test_catalog_size_and_alias_keys(self):
        self.assertGreater(len(set(engine.ALIASES.values())), 12000)
        self.assertGreater(len(engine.ALIASES), 75000)
        self.assertNotIn((), engine.ALIASES)
