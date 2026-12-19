"""Refresh the embedded English ESCO labels. See OCCUPATION_COVERAGE.md."""
import ast
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ENGINE = Path(__file__).resolve().parents[1] / "resume-scorer/scripts/resume_scorer.py"
ARCHIVE_SHA256 = "f9761b0b52be1828b38a3e5e0ae59a93a7b0ce358bc800f52f57a8b002adeb3e"
# Avoid treating ordinary nouns, software homonyms or demographic attributes
# as requirements. Single-word skills are explicitly curated in the engine.
EXCLUDE = re.compile(
    r"\b(?:gender|ethnicity|race|marital|nationality|religion|religious|age|disability|sex|"
    r"pregnancy|sexual|veteran|male|female|pronouns|citizenship|orientation|native speaker|"
    r"born|believer|personal characteristics|religions|islam|christianity|hinduism|judaism|"
    r"email address|home address|phone number|first name|last name|password|"
    r"not|never|without|no|etc|or|must|required|mandatory|preferred|optional)\b", re.I)
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9 +#.&'’-]{2,69}")
TOKEN = re.compile(r"c\+\+|[cf]#|\.net\b|\w+(?:\.\w+)*", re.I)


def key(label):
    return tuple(TOKEN.findall(label.casefold()))


def build(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected archive. Verify the ESCO source before changing the pin.")
    source = ENGINE.read_text(encoding="utf-8")
    blocks = {n.targets[0].id: n.value.value for n in ast.parse(source).body
              if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
              and isinstance(n.value, ast.Constant)}
    curated = {key(term) for name in ["CATALOG", "ROLE_SKILLS", "TOPICS"]
               for term in re.split(r"[\n;|]", blocks[name]) if term}
    # Preserve existing skill names in longer expressions and keep the
    # diagnostics separate. Do not allow competing aliases to silently win.
    def usable(label):
        tokens = key(label)
        return (2 <= len(tokens) <= 7 and LABEL.fullmatch(label)
                and not EXCLUDE.search(label)
                and not any(tokens[i:j] in curated for i in range(len(tokens))
                            for j in range(i + 1, len(tokens) + 1)))

    labels = defaultdict(set)
    owners = defaultdict(set)
    concepts = set()
    with ZipFile(path) as archive, archive.open("skills_en.csv") as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig")):
            if row["status"] != "released":
                continue
            concepts.add(row["conceptUri"])
            title = row["preferredLabel"].strip()
            if not usable(title):
                continue
            for label in [title, *row["altLabels"].splitlines()]:
                if usable(label):
                    labels[title].add(label)
                    owners[key(label)].add(title)
    if len(concepts) != 13939:
        raise ValueError("Unexpected ESCO release")
    rows = []
    for title in sorted(labels):
        if len(owners[key(title)]) > 1:
            continue
        seen = {key(title)}
        row = [title]
        for alias in sorted(labels[title]):
            k = key(alias)
            if k not in seen and len(owners[k]) == 1:
                seen.add(k)
                row.append(alias)
        rows.append("|".join(row))
    start = source.index('ESCO = """\n') + len('ESCO = """\n')
    end = source.index('"""', start)
    ENGINE.write_text(source[:start] + "\n".join(rows) + "\n" + source[end:],
                      encoding="utf-8", newline="\n")
    print(f"{len(rows)} ESCO labels and {sum(row.count('|') for row in rows)} alternatives")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
