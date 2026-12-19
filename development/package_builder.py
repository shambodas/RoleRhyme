"""Create one reproducible, allowlisted buyer package and verify it before replacing."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from package_validator import RELEASE, SKILL, source_files, validate


def build(destination: Path = RELEASE) -> Path:
    files = source_files()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as folder:
        stage = Path(folder) / "candidate.zip"
        with ZipFile(stage, "w") as archive:
            for path, contents in files.items():
                entry = ZipInfo(f"{SKILL.name}/{path}", (2026, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, contents, compress_type=ZIP_DEFLATED, compresslevel=9)
        validate(stage)
        stage.replace(destination)
    return destination


if __name__ == "__main__":
    print(build())
