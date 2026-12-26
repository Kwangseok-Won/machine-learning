"""Check chapter panels and run their programs with the worker helper."""

import json
import runpy
import unittest
from pathlib import Path
from textwrap import dedent

import practice

SITE = Path(__file__).resolve().parent
HARNESS = runpy.run_path(str(SITE.parent / "decks/interactive/practice.py"))


def task(code, **files):
    return json.dumps(
        {"name": "example.py", "files": files, "code": code, "stdin": "42\n"}
    )


def run(code, **files):
    return json.loads(HARNESS["run_example"](task(code, **files)))


class PracticeTest(unittest.TestCase):
    def test_chapter_programs(self):
        expected = ["day2" if i == 3 else f"ch{i}" for i in range(1, 21)]
        self.assertEqual(list(practice.CHAPTERS), expected)
        for key in expected:
            with self.subTest(key=key):
                html = (SITE / "out" / key / "index.html").read_text(encoding="utf-8")
                self.assertEqual(html.count('id="python-practice"'), 1)
                self.assertIn(practice.starter(key), html)
                self.assertIn('src="../editor.js"', html)
                _, _, code, output = practice.CHAPTERS[key]
                result = run(dedent(code).strip())
                self.assertEqual(result["error"], "", result["text"])
                self.assertEqual(result["text"].strip(), output)

    def test_worker_and_editors(self):
        publish = json.loads((SITE / "publish_files.json").read_text(encoding="utf-8"))
        self.assertEqual(publish["python_worker.js"]["contentType"], "text/javascript")
        for key in ["solutions", "depth", "cone", "dwa", "midterm1", "exercise1"]:
            html = (SITE / "out" / key / "index.html").read_text(encoding="utf-8")
            self.assertIn('src="../editor.js"', html, key)

    def test_imports_and_fresh_drafts(self):
        modules = {
            "helper.py": "import other\nimport numpy",
            "other.py": "from helper import x\nimport cv2",
        }
        self.assertEqual(
            HARNESS["packages"](task("from helper import f", **modules)),
            ["numpy", "opencv-python"],
        )
        for number in (1, 5):
            result = run(
                "import helper\nprint(int(input()) + helper.n)",
                **{"helper.py": f"n = {number}"},
            )
            self.assertEqual(result["text"], f"{42 + number}\n")
        self.assertEqual(run("import helper")["error"], "ModuleNotFoundError")

    def test_isolation_errors_and_output_limit(self):
        self.assertFalse(run("a = 1")["error"])
        self.assertEqual(run("print(a)")["error"], "NameError")
        self.assertEqual(run("if")["error"], "SyntaxError")
        self.assertEqual(run("input()\ninput()")["error"], "EOFError")
        result = run("print('x' * 70000)")
        self.assertTrue(result["truncated"])
        self.assertEqual(len(result["text"]), 64000)


if __name__ == "__main__":
    unittest.main()
