"""Check the generated study links after gen_data.py --study-links and build.py."""

import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1] / "site"
sys.path.insert(0, str(SITE))
import anchors  # noqa: E402
import build_site  # noqa: E402
import preview  # noqa: E402


class CourseIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pages = anchors.load_pages()
        cls.pages = {p["key"]: p for p in pages["pages"] if p["joined"]}
        cls.public = json.loads((SITE / "public.json").read_text(encoding="utf-8"))[
            "pages"
        ]
        source = (HERE / "course-index.html").read_text(encoding="utf-8")
        cls.index, _ = build_site.rewrite_links(source, pages, set(cls.pages), "")

    def test_header_and_chapter_cards(self):
        sets = self.index.split('<dd class="study-sets">', 1)[1].split("</dd>", 1)[0]
        self.assertNotIn('target="_blank"', sets)
        self.assertNotIn("&amp;quot;", sets)
        expected = []
        for number in range(1, 25):
            key = "day2" if number == 3 else f"ch{number}"
            page = self.pages[key]
            self.assertTrue(self.public[key])
            self.assertTrue(anchors.source_of(page).is_file())
            self.assertTrue(page["label"].startswith(f"{number}장 "))
            expected.append((page["site_path"], page["label"]))
            card = self.index.split(f'id="ch-{number}"', 1)[1].split("</li>", 1)[0]
            self.assertIn(f'href="{page["site_path"]}"', card)
        links = re.findall(r'<a [^>]*href="([^"]+)"[^>]*>([^<]+)</a>', sets)
        self.assertEqual(links[:-1], expected)
        self.assertEqual(links[-1][0], self.pages["team"]["site_path"])

    def test_index_folds_keep_their_headings_and_links(self):
        tree = preview.parse(anchors.link_units(self.index))
        for key in ("slides", "days", "decks", "chapters", "lab", "more", "sources"):
            with self.subTest(key=key):
                section = tree.ids[key]
                folds = [n for n in section.walk() if n.tag == "details"]
                self.assertEqual(len(folds), 1)
                fold = folds[0]
                self.assertNotIn("open", fold.attrs)
                summary = fold.elements()[0]
                self.assertEqual(summary.tag, "summary")
                self.assertEqual(summary.elements()[0].tag, "h2")
                self.assertIn(f"#{key}", [n.attrs.get("href") for n in summary.walk()])
                self.assertIsNotNone(preview.first_heading(section))

    def test_december_28_uses_the_edition_read_in_class(self):
        data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
        day = next(d for d in data["days"] if d["date"] == "2026-12-28")
        refs = [
            ref
            for slot in day["slots"]
            for ref in slot["refs"]
            if ref["deck"].startswith("learn")
        ]
        self.assertEqual(
            [(r["deck"], r["start"], r["until"]) for r in refs], [("learn4b", 75, 128)]
        )
        self.assertEqual(
            [(s["n"], s["page"]) for s in refs[0]["chips"]], [(19, 75), (20, 99)]
        )
        first_day = next(d for d in data["decks"] if d["id"] == "learn5b")
        self.assertEqual([s["n"] for s in first_day["sessions"]], [21, 22, 23])

    def test_every_deck_has_a_direct_study_route(self):
        data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
        missing = []
        for deck in data["decks"]:
            key = deck["id"]
            if not all(part.get("study") for part in deck["sessions"] or [deck]):
                missing.append(key)
        self.assertEqual(missing, [])
        for deck in data["decks"]:
            key = deck["id"]
            if key in {"slam12a", "slam12b", "slam3", "slam4"}:
                self.assertEqual(deck["root"], "book")
            if key in {"slam3", "slam4"} or key.startswith("field"):
                page = "slamdeep" if key.startswith("slam") else f"ch{20 + int(key[-1])}"
                source = anchors.source_of(self.pages[page]).read_text(encoding="utf-8")
                for session in deck["sessions"]:
                    anchor = f"s{session['n']}"
                    self.assertRegex(session["study"]["url"], rf"#{page}/{anchor}$")
                    self.assertEqual(source.count(f'id="{anchor}"'), 1)

    def test_team_project_decks_link_to_their_own_lessons(self):
        data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
        team = [d for d in data["decks"] if d["course"] == "team"]
        self.assertEqual([d["id"] for d in team], [f"team{i}" for i in range(1, 17)])
        self.assertEqual(sum(d["pages"] for d in team), 310)
        source = anchors.source_of(self.pages["team"]).read_text(encoding="utf-8")
        for day, deck in enumerate(team, 1):
            with self.subTest(day=day):
                self.assertTrue(deck["slides"])
                self.assertRegex(deck["study"]["url"], rf"[/#]day{day}$")
                self.assertEqual(source.count(f'id="day{day}"'), 1)
                self.assertIn(f'data-checks="day{day}"', source)
                if day >= 11:
                    self.assertTrue(deck["redrawn"])
        final = source.split('id="day16"', 1)[1].split("</section>", 1)[0]
        self.assertIn('data-deck="team13" data-deck-page="10"', final)
        self.assertIn('data-deck="team16" data-deck-page="18"', final)

    def test_session_links_from_all_editions(self):
        data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
        decks = {d["id"]: d["sessions"] for d in data["decks"]}
        for key, editions, numbers in [
            ("ch16", ["learn2", "learn2b", "learn2c"], range(6, 11)),
            ("ch18", ["learn4", "learn4b", "learn4stage"], range(16, 19)),
            ("ch19", ["learn4", "learn4b", "learn4stage"], range(19, 21)),
            ("ch20", ["learn5", "learn5stage"], range(21, 26)),
            ("ch20", ["learn5b"], range(21, 24)),
        ]:
            page = self.pages[key]
            ids = anchors.all_ids(anchors.source_of(page).read_text(encoding="utf-8"))
            for deck in editions:
                sessions = {s["n"]: s["study"] for s in decks[deck]}
                for n in [6] if deck == "learn2c" else numbers:
                    anchor = f"{key}-sessions-{n}"
                    self.assertIn(anchor, ids)
                    self.assertEqual(sessions[n]["url"], page["url"] + "/" + anchor)
                    href = f'href="{page["site_path"]}#{anchor}"'
                    self.assertTrue(href in self.index, f"Missing index link {href}")


if __name__ == "__main__":
    unittest.main()
