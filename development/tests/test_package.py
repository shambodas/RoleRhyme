"""Check buyer-package boundaries with local temporary archives only."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from package_builder import build
import package_validator as validator


class ReleaseTests(unittest.TestCase):
    def test_reproducible_and_minimal(self):
        with TemporaryDirectory() as folder:
            a = build(Path(folder) / "a.zip")
            b = build(Path(folder) / "b.zip")
            self.assertEqual(a.read_bytes(), b.read_bytes())
            files = validator.validate(a)
            self.assertEqual(len(files), 7)
            self.assertEqual(sum(name.endswith("SKILL.md") for name in files), 1)
            code = files["scripts/resume_scorer.py"].decode("utf-8")
            validator.check_script(code)
            with self.assertRaisesRegex(ValueError, "logic exceeds"):
                validator.check_script(code + "\n# " + "x" * 20_000)

    def test_unlisted_members_rejected(self):
        with TemporaryDirectory() as folder:
            for name in ("../outside.txt", "extra/SKILL.md", ".env", "payload.exe", "debug.pyc"):
                target = build(Path(folder) / "test.zip")
                with zipfile.ZipFile(target, "a") as archive:
                    archive.writestr(name, "test")
                with self.assertRaises(ValueError):
                    validator.validate(target)

    def test_source_mismatch(self):
        files = validator.source_files()
        with TemporaryDirectory() as folder:
            target = Path(folder) / "different.zip"
            with zipfile.ZipFile(target, "w") as archive:
                for name, data in files.items():
                    archive.writestr("resume-scorer/" + name, data + b"\n")
            with self.assertRaisesRegex(ValueError, "differs"):
                validator.validate(target)

    def test_frontmatter_and_links(self):
        files = validator.source_files()
        for marker in (b"name: resume-scorer", b"description:", b"scripts/resume_scorer.py"):
            modified = dict(files)
            modified["SKILL.md"] = files["SKILL.md"].replace(marker, b"wrong")
            with self.assertRaises(ValueError):
                validator.check_files(modified)

    def test_no_dependency_or_sibling_reads(self):
        files = validator.source_files()
        for code in (b"import sklearn", b"open('table.json')", b"import socket", b"eval(text)"):
            modified = dict(files)
            modified["scripts/resume_scorer.py"] += b"\n" + code
            with self.assertRaises(ValueError):
                validator.check_files(modified)

    def test_flag_sensitive_or_binary_content(self):
        files = validator.source_files()
        for value in (b"sample@example.invalid", b"\0", b"-----BEGIN PRIVATE KEY-----"):
            modified = dict(files)
            modified["references/limitations.md"] += value
            with self.assertRaises(ValueError):
                validator.check_files(modified)
