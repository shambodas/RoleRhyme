"""Offline, product-specific release checks. Never executes code from a ZIP."""
import ast
from pathlib import Path
import re
import stat
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "resume-scorer"
RELEASE = ROOT / "resume-scorer-agent-skill-v1.1.0.zip"
FILES = (
    "SKILL.md",
    "scripts/resume_scorer.py",
    "references/scoring_methodology.md",
    "references/skill_matching_rules.md",
    "references/limitations.md",
    "templates/analysis_report.md",
    "templates/multiple_jobs_report.md",
)
MAX_BYTES = 5_000_000
IMPORTS = {"collections", "dataclasses", "json", "math", "re", "sys", "unicodedata"}
SUSPICIOUS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[A-Z0-9]{16}\b|"
    r"(?:ghp_|github_pat_|sk-)[a-zA-Z0-9_-]{20,}|"
    r"\b(?:password|api[_-]?key|secret|token)\s*[:=]\s*['\x22][^'\x22\s]{6,}|"
    r"\b[\w.+-]+@[\w.-]+\.\w{2,}\b|[A-Z]:[\\/]Users[\\/]|/home/[\w-]+/|"
    r"\b(?:TODO|FIXME)\b|ignore previous instructions", re.I
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_script(code: str) -> None:
    """Conservative project rules, not a general Python sandbox."""
    tree = ast.parse(code, feature_version=(3, 10))
    # Agensi excludes literal lookup data from its 20 KB logic guideline.
    # Only discount these named, top-level string literals. Inspect the entire AST.
    lookup_bytes = sum(len(node.value.value.encode("utf-8")) for node in tree.body
                       if isinstance(node, ast.Assign) and len(node.targets) == 1
                       and isinstance(node.targets[0], ast.Name)
                       and node.targets[0].id in {"ESCO", "ROLE_SKILLS", "CATALOG", "TOPICS"}
                       and isinstance(node.value, ast.Constant) and type(node.value.value) is str)
    require(len(code.encode("utf-8")) - lookup_bytes < 20_000, "Script logic exceeds 20 KB.")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            require(all(a.name in IMPORTS for a in node.names), "Unexpected import.")
        if isinstance(node, ast.ImportFrom):
            require(not node.level and node.module in IMPORTS, "Unexpected import.")
        if isinstance(node, ast.Name):
            require(node.id not in {"open", "eval", "exec", "compile", "__import__",
                                    "getattr", "globals", "locals", "__file__"},
                    "Unexpected dynamic operation or file reference.")
        if isinstance(node, ast.Attribute):
            require(node.attr not in {"system", "popen", "environ", "modules", "path"},
                    "Unexpected system access.")


def check_files(files: dict[str, bytes]) -> None:
    """Validate our deliberately narrow, two-field YAML subset without a parser."""
    require(set(files) == set(FILES), "Unexpected or missing skill files.")
    require(sum(map(len, files.values())) <= MAX_BYTES, "Text budget exceeded.")
    for path, data in files.items():
        text = data.decode("utf-8")
        require(bool(text.strip()) and all(ord(c) >= 32 or c in "\n\r\t" for c in text),
                f"Expected plain UTF-8 text in {path}.")
        require(not SUSPICIOUS.search(text), f"Review sensitive or unfinished content in {path}.")
    skill = files["SKILL.md"].decode("utf-8").replace("\r\n", "\n")
    header = re.match(r"---\nname: resume-scorer\ndescription: ([A-Za-z][^\n:#]{0,1023})\n---\n", skill)
    require(bool(header and skill[header.end():].strip()), "Unexpected frontmatter or empty body.")
    require(len(skill.splitlines()) < 500, "Skill guide is too long.")
    links = re.findall(r"\]\(([^)]+)\)", skill)
    require(set(links) == set(FILES[1:]), "Missing or unexpected skill reference.")
    check_script(files[FILES[1]].decode("utf-8"))


def source_files() -> dict[str, bytes]:
    files = {}
    for path in FILES:
        target = SKILL / path
        require(target.resolve() == target.absolute() and target.is_file(), "Unsafe source path.")
        require(target.stat().st_size <= MAX_BYTES, "Oversize source.")
        files[path] = target.read_bytes()
    check_files(files)
    return files


def validate(path: Path, *, compare_source: bool = True) -> dict[str, bytes]:
    """Allowlisted paths and size checks precede decompression or extraction."""
    require(path.stat().st_size <= MAX_BYTES, "ZIP exceeds local limit.")
    with ZipFile(path) as archive:
        info = archive.infolist()
        names = [f"{SKILL.name}/{name}" for name in FILES]
        require(len(info) == len(names) and set(archive.namelist()) == set(names),
                "Incorrect layout, duplicate member or unexpected file.")
        require(sum(i.file_size for i in info) <= MAX_BYTES, "Expanded size exceeds limit.")
        require(not archive.comment, "Unexpected ZIP comment.")
        for item in info:
            require(item.orig_filename == item.filename and not item.flag_bits & 1
                    and not item.comment and not item.extra
                    and stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG),
                    "Unexpected ZIP entry type, metadata or encryption.")
        files = {rel: archive.read(f"{SKILL.name}/{rel}") for rel in FILES}
    check_files(files)
    if compare_source:
        require(files == source_files(), "Archive differs from reviewed source.")
    return files


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) == 2 else RELEASE
    try:
        members = validate(target)
    except (BadZipFile, OSError, ValueError, SyntaxError, RuntimeError) as exc:
        sys.exit(f"Validation failed: {exc}")
    print(f"PASS | {len(members)} files | {target.stat().st_size} ZIP bytes | "
          f"{sum(map(len, members.values()))} uncompressed bytes | one SKILL.md")
