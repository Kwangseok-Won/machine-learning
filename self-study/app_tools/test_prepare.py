"""Smoke tests for the prepared public assets. Run after prepare.py."""

import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import prepare
from prepare import COURSE, pages


class CourseTest(unittest.TestCase):
    def test_public_tree(self):
        plan = pages.Plan()
        expected = {f"decks/{deck}/index.html" for deck in plan.decks}
        expected.update(
            pages.nav.by_key(plan.site)[key]["site_path"] for key in plan.pages
        )
        if "day2" in plan.pages:
            expected.add("runner/index.html")
        actual = {p.relative_to(COURSE).as_posix() for p in COURSE.rglob("index.html")}
        self.assertEqual(expected, actual)
        for rel, (_, digest) in pages.records(plan).items():
            if plan.holds(rel):
                self.assertTrue(prepare.valid(COURSE / rel, digest), rel)
        for rel in pages.load(pages.HERE / "publish_files.json"):
            if rel.startswith("lab/rec/"):
                self.assertTrue((COURSE / rel).is_file(), rel)

    def test_chapter_practice(self):
        worker = COURSE / "python_worker.js"
        self.assertEqual(
            worker.read_bytes(),
            b'self.PYODIDE_HOME = "runner/pyodide/";\n'
            + (pages.OUT / worker.name).read_bytes(),
        )
        self.assertEqual(
            (COURSE / "editor.js").read_bytes(), (pages.OUT / "editor.js").read_bytes()
        )
        for n in range(1, 21):
            key = "day2" if n == 3 else f"ch{n}"
            path = COURSE / key / "index.html"
            self.assertIn('id="python-practice"', path.read_text(encoding="utf-8"))

    def test_runner(self):
        if "day2" not in pages.Plan().pages:
            self.skipTest("Day 2 is disabled")
        html = (COURSE / "runner/index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'src="([^"]*editor\.js)"', html), ["../editor.js"])
        self.assertIn("window.PyRunner", html)
        self.assertNotIn('id="python-practice"', html)
        self.assertIn('LabKit.boot({"base": "../lab/"', html)
        for section in pages.load(pages.HERE / "anchors.json")["day2"]["anchors"]:
            self.assertIn(f'id="{section["id"]}"', html)

        runtime = COURSE / "runner/pyodide"
        for name, digest in prepare.CORE.items():
            self.assertTrue(prepare.valid(runtime / name, digest), name)
        packages = json.loads((runtime / "pyodide-lock.json").read_bytes())["packages"]
        pending = {"numpy", "matplotlib", "scipy"} | prepare.EXTRA_PACKAGES
        verified = set()
        while pending:
            name = pending.pop()
            package = packages[name]
            filename = runtime / package["file_name"]
            self.assertTrue(prepare.valid(filename, package["sha256"]), name)
            verified.add(name)
            pending.update(set(package["depends"]) - verified)

    def test_reject_bad_asset(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "pyodide.js"
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                prepare.store(path, b"changed", prepare.CORE[path.name])
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
