"""Resume Scorer 1.0.0. One UTF-8 request on stdin, one JSON response on stdout."""
from collections import Counter
from dataclasses import dataclass
import json
import math
import re
import sys
import unicodedata

VERSION = "1.0.0"
MAX_BYTES = 1_000_000
MAX_CHARS = 50_000
MAX_JOBS = 10
MAX_FEATURES = 500

# Each line contains distinct concepts separated by semicolons.
# A vertical bar joins equivalent spellings, with the display name first.
CATALOG = """
Python|python3;Java;JavaScript|js;TypeScript|ts;C;C++|cpp;C#|c sharp;F#;R
.NET|dotnet;ASP.NET|aspnet;Go|golang;Rust;Kotlin;Swift;PHP;Ruby;Scala;Bash
MATLAB;Simulink;SQL;HTML|html5;CSS|css3;React|react.js|reactjs;Next.js|nextjs
Node.js|nodejs;Express.js|expressjs;Angular;Vue.js|vuejs|vue;Django;Flask;FastAPI
Spring Boot;Laravel;Tailwind CSS|tailwind;Bootstrap;GraphQL;REST API|rest apis|restful api|restful apis
MySQL;PostgreSQL|postgres;MongoDB;Redis;SQLite;Oracle Database|oracle db
Cassandra;DynamoDB;Firebase;Supabase;Elasticsearch;Snowflake;BigQuery;Kafka|apache kafka
Machine Learning|ml;Deep Learning;Neural Networks|neural network
Natural Language Processing|nlp;Computer Vision;TensorFlow;PyTorch;Keras
scikit-learn|sklearn;XGBoost;LightGBM;pandas;NumPy;Matplotlib;Seaborn
Random Forest|random forests;Logistic Regression;Classification;Regression;Clustering
Feature Engineering;Model Training;Data Preprocessing;Generative AI|genai
RAG|retrieval augmented generation;LangChain;LLM|llms|large language models|large language model
Transformers;Hugging Face|huggingface;MLOps;OpenCV
AWS|amazon web services;Azure|microsoft azure;GCP|google cloud platform|google cloud
Docker;Kubernetes|k8s;Terraform;CI/CD|ci cd|continuous integration and continuous delivery|continuous integration and continuous deployment
Jenkins;GitHub Actions;Vercel;Linux;Git;GitHub;Heroku;Ansible;Prometheus;Grafana
Data Analysis;Data Science;Data Engineering;ETL;Spark|apache spark;Hadoop;Tableau
Power BI|powerbi;Data Visualization|data visualisation;Statistical Analysis;Airflow|apache airflow
Embedded C;Verilog;VHDL;FPGA;UART;SPI;I2C;RTOS;MQTT;PCB Design;DSP|digital signal processing
pytest;JUnit;Selenium;Postman;Excel|microsoft excel;PowerShell;Jira;dbt
"""

# Separate allowlist prevents returning arbitrary document fragments as keywords.
TOPICS = """
unit testing;integration testing;automated testing;test automation;code review;code reviews
accessibility;documentation;debugging;monitoring;observability;incident response
performance tuning;query optimization;database design;system design;root cause analysis
version control;distributed systems;microservices;scalability;reliability;latency
automation;deployment;data pipelines;data modeling;data quality;data cleaning;data validation
model evaluation;experiment design;forecasting;dashboards;reporting;analytics
stakeholder management;project management;mentoring;collaboration;agile;scrum
customer support;technical writing;risk management;quality assurance;process improvement
firmware;signal processing;circuit design;hardware testing;sensor calibration
network security;access control;cloud infrastructure;continuous integration;continuous delivery
real time systems;embedded systems;test plans;technical support;troubleshooting
product development;customer research;user research;prototyping;budget management
financial modeling;inventory management;business intelligence;cross functional teams
sensor fusion;control systems;schematic capture;power electronics;analog design
"""
STOP = set("""
a an the and or but if to for at of in with from by on our your their his her its
is be has was have were do does did been are as it this that these those you we they i my
can could will would may should must also all any who which about into how only so then
us he she them more other such than through including both using use used
age gender sex male female nonbinary race ethnicity nationality religion marital
disability veteran pronouns married single disabled
""".split())

# Preserve technical punctuation before matching ordinary words.
TOKEN = re.compile(r"(?<!\w)c\+\+(?:\d{2})?(?!\w)|(?<!\w)[cf]#(?!\w)|"
                   r"(?<!\w)\.net\b|\w+(?:\.\w+)*", re.I)
SEPARATOR = re.compile(r"[;!?•]|\.(?=\s|$)|\b(?:but|whereas)\b", re.I)
HEADING = re.compile(r"(?:(?:key|technical|core|basic|minimum|required|preferred|desired|"
                     r"essential|mandatory|optional|job|additional|must have|nice to have)"
                     r"\s+)*(?:skills?|"
                     r"qualifications?|requirements?|responsibilities|experience|duties|"
                     r"benefits|summary|about us|must haves?|nice to haves?|bonus|"
                     r"required|preferred|optional|mandatory|essential)", re.I)
REQUIRED = re.compile(r"\b(?:must(?: haves?)?|require[ds]?|requirements?|mandatory|essential|"
                      r"minimum qualifications?|need(?:ed)?|necessary)\b", re.I)
PREFERRED = re.compile(r"\b(?:prefer(?:red)?|desired|optional|nice to haves?|bonus|desirable|"
                       r"a plus|good to have|advantageous)\b", re.I)
# Reduce incidental personal text. The host must still minimize both documents.
PRIVATE = re.compile(r"^(?:name|phone|address|e[- ]?mail|age|gender|nationality|religion|"
                     r"marital status|date of birth|dob|pronouns|race|ethnicity|disability)\s*:"
                     r"|^.{0,50}\bequal (?:employment )?opportunity\b", re.I)
CONTACT = re.compile(r"(?:https?://|www\.)\S+|\S{1,128}@\S+", re.I)
NEGATED = re.compile(r"\b(?:not|no|never|without|lack|lacking|(?:don|haven|didn)['’]t)\b", re.I)
DENIAL = re.compile(
    r"^(?:i\s+)?(?:have\s+|had\s+)?(?:"
    r"(?:no|lack|lacking|without|do not have|don['’]t have)\s+(?:prior\s+|hands on\s+)?"
    r"(?:experience|knowledge|familiarity)\s+(?:with|in|of|using)|"
    r"(?:never|not|haven['’]t|have not|did not|didn['’]t)\s+"
    r"(?:used|worked with|worked on|learned|deployed))\b", re.I
)


def entries(block: str) -> list[str]:
    """Read the embedded lexicons in a predictable order."""
    return block.strip().replace("\n", ";").split(";")


ALIASES = {
    tuple(TOKEN.findall(alias.casefold())): row.split("|")[0]
    for row in entries(CATALOG) for alias in row.split("|")
}
LONGEST = max(map(len, ALIASES))
KEYWORDS = {tuple(item.split()): item for item in entries(TOPICS)}


class InputError(ValueError):
    """Only fixed, safe messages may be returned to the caller."""


@dataclass
class Document:
    counts: Counter
    skills: dict[str, str]
    topics: set[str]
    review: set[str]
    denied: set[str]


def priority(clause: str, section: str) -> str:
    """An explicit local cue overrides a heading. Conflicting cues stay uncertain."""
    required = bool(REQUIRED.search(clause))
    preferred = bool(PREFERRED.search(clause))
    if NEGATED.search(clause) or (required and preferred):
        return "uncertain"
    if required:
        return "required"
    if preferred:
        return "preferred"
    return section


def extract(words: list[str]) -> tuple[list[str], set[str]]:
    """Use the longest exact alias at each position. Never match a substring."""
    terms, found = [], set()
    folded = [word.casefold() for word in words]
    for i, word in enumerate(folded):
        if re.fullmatch(r"c\+\+\d\d", word):
            folded[i] = "c++"
    i = 0
    while i < len(words):
        for size in range(min(LONGEST, len(words) - i), 0, -1):
            skill = ALIASES.get(tuple(folded[i:i + size]))
            if not skill:
                continue
            # Lowercase English "go" is usually a verb. Prefer explicit Golang.
            following = folded[i + 1] if i + 1 < len(folded) else ""
            if folded[i] == "go" and (words[i] == "go" or following in {
                    "to", "live", "through", "beyond", "ahead"}):
                continue
            found.add(skill)
            terms.append(skill.casefold())
            i += size
            break
        else:
            word = folded[i]
            if len(word) > 1 and word not in STOP and any(c.isalpha() for c in word):
                terms.append(word)
            i += 1
    return terms, found


def record(skills: dict[str, str], found: set[str], kind: str) -> None:
    """Keep explicit cues. Record opposing explicit mentions as a conflict."""
    for skill in found:
        previous = skills.get(skill, "uncertain")
        if previous == "uncertain":
            skills[skill] = kind
        elif kind != "uncertain" and previous != kind:
            skills[skill] = "conflict"


def parse(text: str, field: str) -> Document:
    """Create comparable features, skill mentions and curated keyword sets."""
    if not isinstance(text, str) or not text.strip():
        raise InputError(f"{field} must be non-empty text.")
    if len(text) > MAX_CHARS:
        raise InputError(f"{field} exceeds 50000 characters.")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffd]", text):
        raise InputError(f"{field} contains invalid characters. Supply clean text.")
    text = unicodedata.normalize("NFKC", text)
    if len(text) > MAX_CHARS:
        raise InputError(f"{field} exceeds 50000 normalized characters.")
    counts, skills, topics = Counter(), {}, set()
    review, denied = set(), set()
    section = "uncertain"
    for line in text.splitlines():
        line = line.lstrip(" \t•*-#").rstrip()
        if PRIVATE.search(line):
            continue
        line = CONTACT.sub(" ", line)
        line = re.sub(r"\bR\s*&\s*D\b|\bC[- ](?:suite|level)\b", " ", line, flags=re.I)
        line = re.sub(r"[-‐‑–—]+", " ", line)
        line = re.sub(r"\bCI\s*/\s*CD\b", "CI CD", line, flags=re.I)
        head, colon, body = line.partition(":")
        if len(head) < 80 and HEADING.fullmatch(head.strip()):
            section = priority(head, "uncertain")
            if not colon:
                continue
            line = body
        for clause in SEPARATOR.split(line):
            kind = priority(clause, section)
            check_context = NEGATED.search(clause) or re.search(r"\bor\b", clause, re.I)
            denial = field == "resume" and DENIAL.match(clause.strip())
            terms = []
            # Keep phrase aliases within list items. Lists still contribute bigrams.
            for part in re.split(r"[,/:|()\[\]]", clause):
                words = TOKEN.findall(part)
                if not words:
                    continue
                tokens, found = extract(words)
                terms.extend(tokens)
                if denial:
                    denied.update(found)
                else:
                    record(skills, found, kind)
                if check_context or denial:
                    review.update(found)
                lower = [w.casefold() for w in words]
                for i in range(len(lower)):
                    for size in range(1, min(3, len(lower) - i) + 1):
                        key = tuple(lower[i:i + size])
                        if key in KEYWORDS:
                            topics.add(KEYWORDS[key])
            counts.update((term,) for term in terms)
            counts.update(zip(terms, terms[1:]))
    if not counts:
        raise InputError(f"{field} has no usable terms. Supply professional text.")
    # A separate positive mention still counts but remains flagged for review.
    return Document(counts, skills, topics, review, denied - set(skills))


def cosine(left: Counter, right: Counter) -> float:
    """Compute smoothed pairwise TF-IDF cosine, resolving count ties lexically."""
    totals = left + right
    features = sorted(totals, key=lambda term: (-totals[term], term))[:MAX_FEATURES]
    dot = norm_left = norm_right = 0.0
    for term in features:
        df = int(term in left) + int(term in right)
        weight = 1 + math.log(3 / (1 + df))
        a, b = left[term] * weight, right[term] * weight
        dot += a * b
        norm_left += a * a
        norm_right += b * b
    if not norm_left or not norm_right:
        return 0.0
    return round(min(1.0, dot / math.sqrt(norm_left * norm_right)) * 100, 1)


def coverage(found: set[str], target: set[str]) -> dict:
    """Unique mentions count once. Null signals absence of a denominator."""
    matched = found & target
    return {
        "matched": sorted(matched),
        "missing": sorted(target - found),
        "coverage": round(100 * len(matched) / len(target), 1) if target else None,
    }


def compare(resume: Document, job: Document, index: int) -> dict:
    """Return evidence and the two components used in the overall score."""
    known, requested = set(resume.skills), set(job.skills)
    skills = coverage(known, requested)
    skills["job"] = sorted(requested)
    skills["extra"] = sorted(known - requested)
    groups = {name: [] for name in ("required", "preferred", "uncertain")}
    for skill in sorted(requested):
        group = job.skills[skill]
        groups["uncertain" if group == "conflict" else group].append(skill)
    skills["priority"] = groups
    skills["required_gaps"] = sorted(set(groups["required"]) - known)
    skills["review_context"] = sorted((resume.review & requested) | job.review)
    similarity = cosine(resume.counts, job.counts)
    rate = skills["coverage"]
    overall = similarity if rate is None else round(similarity * 0.6 + rate * 0.4, 1)
    return {
        "job_index": index,
        "overall_score": overall,
        "text_similarity": similarity,
        "weights": {"text": 1.0 if rate is None else 0.6,
                    "skills": 0.0 if rate is None else 0.4},
        "skills": skills,
        "keywords": coverage(resume.topics, job.topics),
    }


def analyze(request: dict) -> dict:
    """Accept the familiar single pair or a batch of descriptions in input order."""
    if not isinstance(request, dict) or set(request) not in (
            {"resume", "jd"}, {"resume", "jobs"}):
        raise InputError("Supply resume and exactly one of jd or jobs.")
    jobs = [request["jd"]] if "jd" in request else request["jobs"]
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= MAX_JOBS:
        raise InputError("jobs must be an array of 1 to 10 descriptions.")
    resume = parse(request["resume"], "resume")
    results = [compare(resume, parse(text, f"job {i}"), i)
               for i, text in enumerate(jobs, 1)]
    results.sort(key=lambda row: -row["overall_score"])
    # Competition ranks: equal displayed scores share rank and keep input order.
    for i, row in enumerate(results):
        if not i or row["overall_score"] != results[i - 1]["overall_score"]:
            rank = i + 1
        row["rank"] = rank
    return {"version": VERSION, "resume_skills": sorted(resume.skills),
            "denied_skills": sorted(resume.denied), "results": results}


def unique_object(pairs: list[tuple]) -> dict:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise InputError("Duplicate JSON keys are not allowed.")
    return obj


def reject_number(_: str) -> None:
    raise InputError("Use text values only.")


def check_depth(text: str) -> None:
    """Limit nesting before decoding. Brackets inside JSON strings are data."""
    depth = 0
    quoted = escaped = False
    for char in text:
        if escaped:
            escaped = False
        elif quoted and char == "\\":
            escaped = True
        elif char == '"':
            quoted = not quoted
        elif not quoted and char in "[{":
            depth += 1
            if depth > 2:
                raise InputError("Use one object with at most one array level.")
        elif not quoted and char in "]}":
            depth -= 1
            if depth < 0:
                break  # Let the JSON decoder report invalid syntax.


def main() -> int:
    """Reject bad requests atomically. Do not echo documents or internal errors."""
    status = 0
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise InputError("Request exceeds 1000000 bytes.")
        text = data.decode("utf-8-sig")
        check_depth(text)
        request = json.loads(text, object_pairs_hook=unique_object,
                             parse_constant=reject_number, parse_float=reject_number,
                             parse_int=reject_number)
        response = analyze(request)
    except InputError as error:
        status = 2
        response = {"error": {"code": "invalid_input", "message": str(error)}}
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        status = 2
        response = {"error": {"code": "invalid_json", "message": "Supply one UTF-8 JSON object."}}
    except Exception:
        status = 1
        response = {"error": {"code": "internal_error", "message": "Scoring failed."}}
    sys.stdout.buffer.write((json.dumps(response, allow_nan=False) + "\n").encode("utf-8"))
    return status


if __name__ == "__main__":
    sys.exit(main())
