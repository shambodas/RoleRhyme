"""Developer-only regression experiment. Run only against a trusted original checkout."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "resume-scorer" / "scripts"))
from resume_scorer import analyze

EXAMPLES = ROOT / "examples"
CASES = {
    "Identical stack": ("Python Docker SQL Linux PostgreSQL automation monitoring",) * 2,
    "Partial stack": ("Python Docker SQL Linux PostgreSQL automation monitoring",
                      "Python Docker SQL AWS Kubernetes automation monitoring"),
    "Unrelated": ("Illustration watercolor murals calligraphy photography",
                  "Python Docker SQL Linux PostgreSQL automation monitoring"),
    "Symbols": ("C++ C# .NET CI/CD React.js JavaScript Node.js REST API development",
                "C++ C# CI/CD React.js .NET Node.js REST API development"),
    "Aliases": ("ML NLP JS Postgres K8s monitoring automation integration",
                "Machine Learning natural language processing JavaScript PostgreSQL Kubernetes monitoring automation integration"),
    "No listed skills": ("Maintaining fixtures calibrating sensors inspecting instruments",) * 2,
    "Soft skills": ("Python teamwork communication leadership collaboration workshops",
                    "Python SQL teamwork communication leadership collaboration workshops"),
    "Sensor service": tuple((EXAMPLES / path).read_text(encoding="utf-8") for path in
                            ("sample_resume.txt", "sample_job_description.txt")),
}


def main(source: Path) -> None:
    if not (source / "src" / "scorer.py").is_file():
        sys.exit("Expected the original project root.")
    sys.path.insert(0, str(source.resolve()))
    from src.scorer import analyze as previous

    records = []
    for name, (resume, jd) in CASES.items():
        old = previous(resume, jd)
        new = analyze({"resume": resume, "jd": jd})["results"][0]
        records.append({
            "case": name,
            "original": [old["tfidf_similarity"], old["skill_match_rate"], old["overall_score"]],
            "v1": [new["text_similarity"], new["skills"]["coverage"], new["overall_score"]],
            "overall_delta": round(new["overall_score"] - old["overall_score"], 1),
            "old_gaps": old["skills"]["missing"], "new_gaps": new["skills"]["missing"],
        })
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Pass the trusted original project directory.")
    main(Path(sys.argv[1]))
