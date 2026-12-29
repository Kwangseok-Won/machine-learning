"""Check practice sources, rendered units and the crosswalk back to each slide."""

import json
import re
import sys
import unittest
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "site"))
import anchors  # noqa: E402
import see_also  # noqa: E402


class Practice(unittest.TestCase):
    def test_units_and_citations(self):
        pages = {p["key"]: p for p in anchors.load_pages()["pages"]}
        public = json.loads((ROOT / "site/public.json").read_text(encoding="utf-8"))["pages"]
        expected = {"parts": range(1, 7), "slamdeep": range(13, 25), "pyreview": range(1, 11)}
        for day in range(1, 5):
            expected[f"ch{day + 20}"] = range(5 * day - 4, 5 * day + 1)
        self.assertEqual(set(build.GROUPS), set(expected))
        for key, numbers in expected.items():
            with self.subTest(key=key):
                page = pages[key]
                self.assertTrue(page["joined"] and public[key])
                text = anchors.source_of(page).read_text(encoding="utf-8")
                self.assertEqual(build.render(key, page), text)
                ids = [a["id"] for a in anchors.sections(text)]
                units = [f"s{n}" for n in numbers]
                self.assertEqual([i for i in ids if re.fullmatch(r"s\d+", i)], units)
                self.assertEqual(text.count('<details class="check">'), len(units))
                self.assertEqual(text.count('tex-svg.min.js'), int(r"\(" in text))
                for n in numbers:
                    unit = text.split(f'<h2 id="s{n}"', 1)[1].split('</section>', 1)[0]
                    self.assertIn(f'href="#s{n}"', text)
                    self.assertIn('<summary>', unit)
                    self.assertIn('class="exercise"', unit)
                    self.assertEqual(see_also.copy_problems(re.sub(r"<[^>]+>", "", unit), key), [])
                    refs = re.findall(r'data-deck="(\w+)" data-deck-page="(\d+)"', unit)
                    self.assertGreaterEqual(len(refs), 3)
                    for deck, p in refs:
                        self.assertEqual(build.destination(deck, n), key)
                        lo, hi = build.span(deck, n)
                        self.assertTrue(lo <= int(p) <= hi, (key, n, deck, p, lo, hi))

    def test_wrong_period_or_deck_is_rejected(self):
        self.assertEqual(build.span("field1", 2), (17, 28))
        self.assertEqual(build.span("slam3", 18), (44, 54))
        self.assertEqual(build.span("slam4", 19), (3, 11))
        for deck, n in (("field1", 6), ("slam3", 19), ("py8a", 8), ("makeup", 0)):
            with self.subTest(deck=deck, n=n), self.assertRaises(ValueError):
                build.destination(deck, n)


if __name__ == "__main__":
    unittest.main()
