"""Pass local UTF-8 text files to the standalone engine without shell interpolation."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "resume-scorer" / "scripts" / "resume_scorer.py"
EXAMPLES = ROOT / "examples"


def read_text(path: Path) -> str:
    with path.open("rb") as stream:
        data = stream.read(200_004)
    if len(data) > 200_003:
        raise ValueError("File too large.")
    return data.decode("utf-8-sig")


def run_engine(script: Path, request: dict) -> dict:
    """Simulate a host's score gate. Never improvise missing or invalid output."""
    try:
        script = script.resolve()
        process = subprocess.run(
            [sys.executable, "-I", "-S", str(script)],
            input=json.dumps(request, ensure_ascii=False).encode("utf-8"),
            cwd=script.parent, capture_output=True, timeout=30, check=False,
        )
        data = json.loads(process.stdout)
        if process.returncode == 2 and isinstance(data, dict) and "error" in data:
            return {"error": data["error"]}
        jobs = len(request["jobs"]) if "jobs" in request else 1
        if process.returncode or data["version"] != "1.0.0" or len(data["results"]) != jobs:
            raise ValueError
        if sorted(row["job_index"] for row in data["results"]) != list(range(1, jobs + 1)):
            raise ValueError
        if not all(isinstance(data[key], list) for key in ("resume_skills", "denied_skills")):
            raise ValueError
        for item in data["results"]:
            scores = [item["overall_score"], item["text_similarity"]]
            for category in ("skills", "keywords"):
                if item[category]["coverage"] is not None:
                    scores.append(item[category]["coverage"])
            for score in scores:
                if type(score) not in (int, float) or not 0 <= score <= 100:
                    raise ValueError
        return data
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, IndexError,
            RecursionError):
        return {"error": {"code": "unavailable", "message": "No verified score is available."}}


def main(paths: list[str]) -> int:
    if not paths:
        files = [EXAMPLES / "sample_resume.txt", EXAMPLES / "sample_job_description.txt"]
    elif 2 <= len(paths) <= 11:
        files = list(map(Path, paths))
    else:
        sys.exit("Supply a resume and 1 to 10 job text files, or no arguments for the demo.")
    try:
        resume, *jobs = map(read_text, files)
    except (ValueError, OSError):
        sys.exit("Cannot read inputs. Check paths, size and UTF-8 encoding.")
    response = run_engine(SCRIPT, {"resume": resume, "jobs": jobs})
    print(json.dumps(response, indent=2))
    return 2 if "error" in response else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
