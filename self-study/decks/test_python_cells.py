"""Check slide extraction without running any example code."""

import json
import unittest
from pathlib import Path

from python_cells import programs


class PythonCells(unittest.TestCase):
    def test_input_cells_in_order(self):
        markup = (
            "<pre>x = <b>4</b>  <i># comment</i> <i>①</i>\nprint(x &lt; 5)</pre>"
            '<pre class="out">print("output")</pre>'
            '<pre>print("# literal")</pre>'
        )
        self.assertEqual(
            programs("py3", markup), ["x = 4\nprint(x < 5)", 'print("# literal")']
        )
        self.assertEqual(programs("git", markup), [])

    def test_skip_non_examples(self):
        for code in (
            "42",
            ">>> x = 1",
            "if True:",
            "print(",
            "return abs(2)",
            'print("한글")',
            "이름 = 1",
            "os.system('id')",
            "import requests",
            "from pathlib import Path",
            "open('out.txt', 'w')",
            "file.unlink()",
        ):
            with self.subTest(code=code):
                self.assertEqual(programs("py8b", f"<pre>{code}</pre>"), [])

    def test_drawings(self):
        root = Path(__file__).parent / "redrawn"
        for deck, page, start in (
            ("py4", 7, "x = []\nprint(x,type(x))"),
            ("pyenv", 50, "a = 1\nb = 4\nprint(a+b)"),
            ("py5", 14, "is_rain = True"),
        ):
            pages = json.loads((root / f"{deck}.json").read_text(encoding="utf-8"))[
                "pages"
            ]
            slide = next(p for p in pages if p["n"] == page)
            self.assertTrue(programs(deck, slide["html"])[0].startswith(start))


if __name__ == "__main__":
    unittest.main()
