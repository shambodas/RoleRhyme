"""Round-trip the verified archive and execute just its script in an empty directory."""
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from demo import EXAMPLES, read_text, run_engine
from package_validator import RELEASE, SKILL, require, validate


def verify(path: Path) -> None:
    members = validate(path)
    request = {"resume": read_text(EXAMPLES / "sample_resume.txt"),
               "jd": read_text(EXAMPLES / "sample_job_description.txt")}
    expected = json.loads(read_text(EXAMPLES / "sample_output.json"))
    with TemporaryDirectory() as folder:
        root = Path(folder)
        # Only files already checked against trusted source are ever written.
        with ZipFile(path) as archive:
            archive.extractall(root / "unpacked")
        unpacked = root / "unpacked" / SKILL.name
        for rel, data in members.items():
            require((unpacked / rel).read_bytes() == data, "Extraction mismatch.")
        engine = unpacked / "scripts" / "resume_scorer.py"
        require(run_engine(engine, request) == expected, "Sample mismatch after extraction.")
        solo = root / "solo"
        solo.mkdir()
        script = solo / "temporary.py"
        shutil.copyfile(engine, script)
        require(run_engine(script, request) == expected, "Standalone sample mismatch.")
        bad = run_engine(script, {"resume": "", "jd": "SQL"})
        require(bad["error"]["code"] == "invalid_input", "Empty input was accepted.")
        batch = run_engine(script, {"resume": request["resume"],
                                    "jobs": [request["jd"], request["resume"]]})
        require([row["job_index"] for row in batch["results"]] == [2, 1], "Bad batch order.")
        require(list(solo.iterdir()) == [script], "Unexpected runtime file.")
    print("PASS | extraction, file identity, sample JSON, standalone use, errors and batch")
    print("SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    verify(RELEASE)
