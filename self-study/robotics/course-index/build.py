# ruff: noqa: E501
# The HTML fragments below read better on one line each.
"""Build course-index.html from data.json and page.template.html (standard library only).

Each section is a native disclosure that can be opened even without scripts. The template opens the sections
addressed by a link or search, and filters by the text of each item.
Search units: elements marked data-leaf; data-group holds leaves and shows all of them when its data-head parts
match; data-box is hidden while a search runs and none of its leaves match.

Run from this folder after gen_data.py:  python build.py
"""

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "course-index.html"
DASH_CHARS = chr(0x2013) + chr(0x2014)  # en dash, em dash
DASHES = re.compile(f"[{DASH_CHARS}]")
COPY_RULES = re.compile(f"[{DASH_CHARS}!{chr(0x2600)}-{chr(0x27BF)}\U0001f300-\U0001faff]")
SOLUTIONS = "b7ede8d2"  # the private answer-key page; never linked from a study page
# The Python course's decks (gen_data.COURSES, root "exercise") form their own group after the robotics courses in the
# deck list and the page finder (since 2026-12-08, kit:text of the run site-1208b).
OWN_GROUP = "python"
# A deck's word for one class period: data.json carries it as "unit" on every deck and on every deck reference of a
# day and of a chapter (gen_data.UNIT; 교시 in the two SLAM decks of 2026-12-11). Data written before that key has
# no word and means 차시.
UNIT = "차시"
# The lab copy that the page labcopy opens (2026-12-02) has code from this chapter on; the example list below was made
# from the copy of 2026-11-25, which has it for chapters 3 to 8.
LAB_COPY_FROM = 3
# Where the sources of this site and the English code (chapters, "영문 코드") are public.
OWN_REPOSITORY = "https://github.com/Kwangseok-Won/machine-learning"


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def ext(url: str, label: str, title: str = "") -> str:
    tip = f' title="{esc(title)}"' if title else ""
    return f'<a href="{esc(url)}" target="_blank"{tip}>{esc(label)}</a>'


def copy_path(path: str, head: bool = False) -> str:
    """Where a file lies in the class repository."""
    mark = " data-head" if head else ""
    return f'<div class="path"{mark}><code>{esc(path)}</code></div>'


def section(key: str, title: str, count: str, body: str, *, searchable: bool = True) -> str:
    """Keep the section link outside the disclosure so it remains visible when collapsed."""
    mark = " data-box" if searchable else ""
    return f"""
<section id="{key}"{mark}><div class="wrap">
  <details class="index-fold">
  <summary data-count="{esc(count)}"><h2>{esc(title)}</h2></summary>{body}
  </details>
</div></section>"""


class Page:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.courses = data["courses"]
        self.pages = data["pages"]
        self.decks = {d["id"]: d for d in data["decks"]}

    def tag(self, course: str) -> str:
        return f'<span class="tag t-{course}">{esc(self.courses[course])}</span>'

    def slide(self, deck_id: str, page: int | None, label: str, cls: str = "") -> str:
        """A page number of a deck: a link to that slide in the site's slide viewer (page None: the viewer's top).
        Without a viewer for the deck it stays plain text."""
        viewer = self.decks[deck_id].get("slides")
        mark = f' class="{cls}"' if cls else ""
        if not viewer:
            return f"<span{mark}>{esc(label)}</span>"
        href = viewer["path"] + (f"#p{page}" if page else "")
        plain = self.decks[deck_id].get("text_only") and not self.decks[deck_id].get("redrawn")
        kind = "글" if plain else "슬라이드"  # the viewer of a text-only deck that was not drawn again shows text
        tip = f' title="{esc(self.decks[deck_id]["short"])} {page}쪽 {kind}"' if page else ""
        return f'<a{mark} href="{esc(href)}"{tip}>{esc(label)}</a>'

    def page_link(self, key: str) -> str:
        page = self.pages[key]
        if not page["published"]:
            return f'<span class="muted">{esc(page["note"] or "아직 없습니다.")}</span>'
        return ext(page["url"], page["title"])

    # ---------------------------------------------------------------- header
    def header(self) -> str:
        # The last class day the index covers. The page is static and cannot know the day it is read,
        # so it names this day as the index's last class day.
        last = next(d for d in self.data["days"] if d["last"])
        slots = " · ".join(f'{s["when"]} {esc(s["title"])}' for s in last["slots"] if not s.get("empty"))
        # Use the same chapter order as the chapter cards, without their supplementary pages.
        sets = []
        for chapter in self.data["chapters"]:
            key = "day2" if chapter["number"] == 3 else f'ch{chapter["number"]}'
            if key in chapter["study"]:
                page = self.pages[key]
                sets.append(ext(page["url"], page["label"], page["title"]) if page["published"]
                            else f'<span class="muted">{esc(page["short"])} 제작 중</span>')
        sets.append(self.page_link("team"))
        # The practice pages (since site:join of the run codex-1214, 2026-12-22): the retrieval trainer and the learner's
        # notebooks. The site's page list, right below the head, has the rest of the group 연습.
        practice = [ext(self.pages[key]["url"], self.pages[key]["title"] if key == "trainer" else self.pages[key]["short"],
                        self.pages[key]["title"])
                    for key in ("trainer", "notebooks", "notebooks1", "notebooks2", "notebooks3", "notebooks4", "notebooks5")
                    if self.pages[key]["published"]]
        practice_row = f'\n    <dt>연습</dt><dd>{" · ".join(practice)}</dd>' if practice else ""
        # The six midterm pages (STUDY_PAGES since midterm:page, shown here since site:join of 2026-12-08) and the four
        # exercise pages (since site:join of the run site-1208b, 2026-12-08).
        exam = [ext(self.pages[key]["url"], self.pages[key]["short"], self.pages[key]["title"])
                for key in ("midterm", "midterm1", "midterm2", "midterm3", "midterm4", "midterm5",
                            "exercise", "exercise1", "exercise2", "exercise3")
                if self.pages[key]["published"]]
        exam_row = f'\n    <dt>시험 대비</dt><dd>{" · ".join(exam)}</dd>' if exam else ""
        anchor = "d-" + last["label"].replace("/", "-")
        return f"""
<header class="top"><div class="wrap">
  <div class="eyebrow">로봇을 움직이는 AI 개발자 · 2026년 11월 16일부터 {int(last["date"][5:7])}월 {int(last["date"][8:10])}일까지</div>
  <h1>로봇 수업 색인</h1>
  <p class="lede">한 학습자가 공부하며 만든 비공식 사이트입니다(<a href="#sources">출처와 메모</a>). 수업 날짜에서 교안 쪽, 자습 페이지, 실험실 예제로 찾아갑니다. 자습 페이지는 「혼자 푸는 사다리」를 빼고 모두 이 사이트 안에 있습니다. 교안 PDF의 모든 쪽을 이 사이트의 슬라이드 보기에 옮겨 두었습니다. 대부분은 그림과 글로 옮겼고, 그림 없이 글만 옮긴 교안도 있습니다. 쪽 번호를 누르면 그 쪽이 열립니다.</p>
  <dl class="now">
    <dt>색인의 마지막 수업일</dt><dd>{esc(last["label"])} ({esc(last["weekday"])}) · {slots} · <a href="#{anchor}">날짜별 진도에서 보기</a></dd>
    <dt>자습 세트</dt><dd class="study-sets">{"".join(sets)}</dd>{practice_row}{exam_row}
  </dl>
</div></header>"""

    def bar(self) -> str:
        return """
<div class="bar"><div class="wrap">
  <div class="search"><label class="sr" for="q">찾기</label><input id="q" type="search" placeholder="찾을 말: 칼만, QoS, URDF, 11/24, p.45, b15" autocomplete="off" spellcheck="false"><span id="count" class="count" aria-live="polite"></span></div>
  <nav class="nav" aria-label="구역"><a href="#slides">슬라이드</a><a href="#days">날짜별</a><a href="#decks">교안별</a><a href="#chapters">장별</a><a href="#lab">실험실</a><a href="#more">그 밖의 자료</a></nav>
</div></div>"""

    # ---------------------------------------------------------------- days
    def go_line(self, chips: list, whole: str = "") -> str:
        """The line under a deck of a day: the study sections and the lab examples of its sessions. `whole` is a link
        to the study section of the whole deck, which goes in front of the sessions' own."""
        study, lab, pending = [whole] if whole else [], [], set()
        for chip in chips:
            link = chip["study"]
            if link and link.get("pending"):
                pending.add(self.pages[link["page"]]["short"])
            elif link:
                study.append(ext(link["url"], str(chip["n"]), link["label"]))
            if chip["lab"] and chip["lab"]["count"]:
                lab.append(f'<a href="#{esc(chip["lab"]["anchor"])}" title="{esc(chip["lab"]["name"])}">{chip["n"]}</a>')
        parts = []
        if study:
            parts.append("<span>자습</span>" + " ".join(study))
        parts.extend(f"<span>{esc(name)} 제작 중</span>" for name in sorted(pending))
        if lab:
            parts.append("<span>실험실</span>" + " ".join(lab))
        if not parts:
            return ""
        return '<div class="go">' + '<span class="sep">·</span>'.join(parts) + "</div>"

    def ref(self, ref: dict) -> str:
        deck = ref["deck"]
        unit = ref.get("unit", UNIT)
        chips = [self.slide(deck, c["page"], f'{c["n"]}{unit} p.{c["page"]}', "chip") for c in ref["chips"]]
        if ref["start"]:
            chips.insert(0, self.slide(deck, ref["start"], f'p.{ref["start"]}부터', "chip"))
        if ref["until"]:
            chips.append(self.slide(deck, ref["until"], f'p.{ref["until"]}까지', "chip"))
        if ref["whole"]:
            chips.append(self.slide(deck, None, f'전체 {ref["pages"]}쪽', "chip"))
        study = ref.get("study")
        # a deck used as a whole: the study section that follows the deck (gen_data.DECK_SECTIONS)
        whole = ext(study["url"], study["label"], self.pages[study["page"]]["title"]) if study and study.get("url") else ""
        go = self.go_line(ref["chips"] or ref.get("whole_study", []), whole)
        return (f'<li><a class="ref-deck" href="#deck-{esc(ref["deck"])}">{esc(ref["short"])}</a>'
                f'<div class="chips">{"".join(chips)}</div>{go}</li>')

    def slot(self, slot: dict) -> str:
        if slot.get("empty"):
            return f'<article class="slot empty" data-leaf><span class="when">{esc(slot["when"])}</span><p>진도 기록이 없습니다.</p></article>'
        tags = "".join(self.tag(c) for c in slot["courses"])
        refs = "".join(self.ref(r) for r in slot["refs"])
        return (f'<article class="slot" data-leaf><div class="slot-meta"><span class="when">{esc(slot["when"])}</span>{tags}</div>'
                f'<h3>{esc(slot["title"])}</h3><p>{esc(slot["text"])}</p><ul class="refs">{refs}</ul></article>')

    def days(self) -> str:
        rows = []
        gaps = {g["before"]: g["text"] for g in self.data["gaps"]}  # weekends and days without a record
        noted = [d["label"] for d in self.data["days"] if d["note"]]
        for day in self.data["days"]:
            if day["date"] in gaps:
                rows.append(f'<li class="weekend" data-leaf>{esc(gaps[day["date"]])}</li>')
            last = " last" if day["last"] else ""
            mark = '<span class="last-mark">색인의 마지막 날</span>' if day["last"] else ""
            anchor = "d-" + day["label"].replace("/", "-")
            # A day that is not in the class summary says under its date where its record comes from.
            note = f'<p class="day-note" data-head>{esc(day["note"])}</p>' if day["note"] else ""
            slots = note + "".join(self.slot(s) for s in day["slots"])
            rows.append(f'<li class="day{last}" id="{anchor}" data-group>'
                        f'<div class="day-date" data-head><span class="md">{esc(day["label"])}</span><span class="dow">{esc(day["weekday"])}</span>{mark}</div>'
                        f'<div class="slots">{slots}</div></li>')
        # What such a day's record is differs from day to day (the learner's own note, or only a deck's file time),
        # so this sentence points to the note under the date instead of naming one source for all of them.
        other = f' {esc(", ".join(noted))}은 수업 정리에 없는 날입니다. 그 기록이 어디서 왔는지는 날짜 아래에 적었습니다.' if noted else ""
        return section("days", "날짜별 진도", f'{len(self.data["days"])}일', f"""
  <p class="fold-note">수업 정리(11/16부터 11/26까지의 진도를 적은 파일)에 적힌 오전과 오후의 진도입니다.{other} 교안 이름을 누르면 아래 교안 목록으로 갑니다. 자습과 실험실 뒤의 번호를 누르면 그 차시나 교시의 자습 절과 실험실 예제로 갑니다.</p>
  <ol class="days">{"".join(rows)}</ol>""")

    # ---------------------------------------------------------------- decks
    def session_row(self, s: dict, deck_id: str) -> str:
        study = s["study"]
        if study is None:
            study_cell = '<span class="muted">없음</span>'
        elif study.get("pending"):
            study_cell = f'<span class="muted">{esc(self.pages[study["page"]]["short"])} 제작 중</span>'
        else:
            study_cell = ext(study["url"], self.pages[study["page"]]["short"], study["label"])
        lab = s["lab"]
        if lab and lab["count"]:
            lab_cell = f'<a href="#{esc(lab["anchor"])}" title="{esc(lab["name"])}">예제 {lab["count"]}개</a>'
        else:
            lab_cell = '<span class="muted">11/25 사본에 없음</span>'
        dates = esc(", ".join(s["dates"]) or "기록 없음")
        if s.get("via"):
            dates += f'<br><span class="meta">({esc(s["via"])} 교안)</span>'
        return (f'<tr data-leaf><td class="num">{s["n"]}</td><td>{esc(s["topic"])}</td>'
                f'<td class="pg">{self.slide(deck_id, s["page"], "p." + str(s["page"]))}</td><td>{esc(s["book"])}</td><td class="when-col">{dates}</td>'
                f"<td>{study_cell}</td><td>{lab_cell}</td></tr>")

    def deck(self, deck: dict) -> str:
        dates = ("수업 " + ", ".join(deck["dates"])) if deck["dates"] else ""
        meta = " · ".join(x for x in (f'{deck["pages"]}쪽', dates) if x)
        note = f'<p class="note" data-head>{esc(deck["note"])}</p>' if deck["note"] else ""
        if deck["sessions"]:
            rows = "".join(self.session_row(s, deck["id"]) for s in deck["sessions"])
            table = (f'<div class="table-wrap"><table class="sessions"><thead><tr><th>{esc(deck.get("unit", UNIT))}</th><th>주제</th><th>시작 쪽</th>'
                     f"<th>책</th><th>수업</th><th>자습</th><th>실험실</th></tr></thead><tbody>{rows}</tbody></table></div>")
        elif deck["parts"]:
            rows = "".join(f'<tr data-leaf><td class="pg">{self.slide(deck["id"], p["page"], "p." + str(p["page"]))}</td><td>{esc(p["label"])}</td></tr>' for p in deck["parts"])
            table = f'<div class="table-wrap"><table class="parts"><thead><tr><th>쪽</th><th>내용</th></tr></thead><tbody>{rows}</tbody></table></div>'
        else:
            table = ""  # a deck without sessions or parts (the Python course's decks)
        label = "글 보기" if deck.get("text_only") and not deck.get("redrawn") else "슬라이드 보기"
        view = f'<span class="see">{self.slide(deck["id"], None, label)}</span>' if deck.get("slides") else ""
        study = deck.get("study")
        if study and study.get("url"):
            view += f'<span class="see">{ext(study["url"], "자습 절", study["label"])}</span>'
        return (f'<article class="deck" id="deck-{esc(deck["id"])}" data-group>'
                f'<header class="deck-head" data-head>{self.tag(deck["course"])}<h3>{esc(deck["name"])}</h3><span class="meta">{esc(meta)}</span>{view}</header>'
                f'{copy_path(deck["path"], head=True)}{note}{table}</article>')

    def deck_section(self) -> str:
        robotics = [d for d in self.data["decks"] if d["course"] != OWN_GROUP]
        own = [d for d in self.data["decks"] if d["course"] == OWN_GROUP]
        cards = "".join(self.deck(d) for d in robotics)
        group = ""
        if own:
            # The Python course's decks live in another folder (gen_data.ROOTS) and have no class days in this index.
            group = (f'\n  <div class="dgroup" data-box><h3 class="sgroup">{esc(self.courses[OWN_GROUP])} 교안</h3>'
                     f'<p class="sgroup-p">2026년 9~10월 파이썬 과정의 교안 PDF {len(own)}개입니다. 이 색인에 수업 날짜는 없습니다.</p>'
                     f'<div class="decks">{"".join(self.deck(d) for d in own)}</div></div>')
        return section("decks", "교안별 쪽 찾기", f'{len(self.decks)}개', f"""
  <p class="fold-note">수업 교안 PDF 가운데 이 색인이 다루는 교안 {len(robotics)}개입니다. docs/는 수업 저장소의 폴더입니다. additional/은 교재 저장소의 폴더입니다. PDF 파일은 이 사이트에 없습니다. 내용은 슬라이드 보기에 옮겼습니다. 시작 쪽은 차시나 교시의 표지가 있는 쪽입니다. 쪽 번호를 누르면 이 사이트의 슬라이드 보기에서 그 쪽이 열립니다.</p>
  <div class="decks">{cards}</div>{group}""")

    # ---------------------------------------------------------------- slides
    def slides_section(self) -> str:
        """The slide search over every deck (the script in the template loads decks/search.json on the first
        keystroke) and the list of decks, each with its cover, linking to its slide viewer."""
        decks = [d for d in self.data["decks"] if d.get("slides")]
        if not decks:
            return ""
        total = sum(d["slides"]["pages"] for d in decks)
        redrawn = [d for d in decks if d.get("redrawn")]
        text_only = [d for d in decks if d.get("text_only") and not d.get("redrawn")]
        count = max((d["slides"]["cover"] or {}).get("index", 0) for d in decks) + 1
        rules = [f".sdecks .cover img{{width:{count * 100}%}}"]
        cards: dict[bool, list] = {False: [], True: []}  # the robotics courses' decks, then the Python course's
        for d in decks:
            viewer = d["slides"]
            cover = ""
            if viewer.get("cover"):
                k = viewer["cover"]["index"]
                rules.append(f".sdecks .cover img.cv{k}{{left:-{k * 100}%}}")
                cover = f'<span class="cover"><img class="cv{k}" src="decks/covers.webp" alt="" loading="lazy" decoding="async"></span>'
            elif d.get("redrawn"):
                cover = f'<span class="cover tcard"><span class="tcard-l">다시 그린 교안</span><span class="tcard-n">글, 표, 그림 {viewer["pages"]}쪽</span></span>'
            elif d.get("text_only"):
                # A text-only deck has no picture: its card shows a text label where the others show their cover.
                cover = f'<span class="cover tcard"><span class="tcard-l">글로 옮긴 교안</span><span class="tcard-n">그림 없이 {viewer["pages"]}쪽</span></span>'
            when = ("수업 " + ", ".join(d["dates"])) if d["dates"] else "수업 기록 없음"
            cards[d["course"] == OWN_GROUP].append(
                f'<li><a class="sdeck" href="{esc(viewer["path"])}">{cover}<span class="sdeck-t">{esc(d["name"])}</span>'
                f'<span class="sdeck-m">{self.tag(d["course"])} {viewer["pages"]}쪽 · {esc(when)}</span></a></li>')
        how = (f"교안 PDF {len(decks)}개, {total}쪽을 옮긴 학습자의 공부용 사본입니다. 그 가운데 {len(decks) - len(text_only) - len(redrawn)}개는 "
               "쪽마다 그림과 글로 옮겼습니다."
               + (f" {len(redrawn)}개는 글과 표와 그림을 모두 다시 그렸습니다." if redrawn else "")
               + (f" {len(text_only)}개는 그림 없이 글만 옮겼습니다." if text_only else ""))
        own = ""
        if cards[True]:
            own = (f'\n  <h3 class="sgroup">{esc(self.courses[OWN_GROUP])} 교안</h3>'
                   '<p class="sgroup-p">2026년 9~10월 파이썬 과정의 교안입니다. 코드 화면은 글자를 읽어(OCR) 코드로 옮겼습니다.</p>'
                   f'\n  <ul class="sdecks">{"".join(cards[True])}</ul>')
        return section("slides", "교안 슬라이드", f'{total:,}쪽', f"""
  <style>{"".join(rules)}</style>
  <p class="fold-note">{how} 슬라이드에 적힌 글에서 낱말을 찾거나, 교안을 골라 처음부터 넘겨 봅니다. 교안의 저작권은 강사에게 있습니다. 슬라이드에는 다른 곳에서 가져온 사진과 로고도 있고, 그 권리는 각 저작권자에게 있습니다.</p>
  <div class="ssearch"><label for="sq">슬라이드 글에서 찾기</label><input id="sq" type="search" placeholder="예: 칼만 이득, QoS, robot_state_publisher" autocomplete="off" spellcheck="false"><span id="scount" class="count" aria-live="polite"></span></div>
  <ol id="shits" class="shits" hidden></ol>
  <p id="smore" class="smore" hidden></p>
  <ul class="sdecks">{"".join(cards[False])}</ul>{own}""", searchable=False)

    # ---------------------------------------------------------------- chapters
    def chapter(self, ch: dict) -> str:
        decks = []
        for ref in ch["refs"]:
            unit = esc(ref.get("unit", UNIT))
            span = f'{ref["first"]}~{ref["last"]}{unit}' if ref["first"] != ref["last"] else f'{ref["first"]}{unit}'
            start = self.slide(ref["deck"], ref["page"], f'p.{ref["page"]}부터')
            decks.append(f'<a href="#deck-{esc(ref["deck"])}">{esc(ref["short"])}</a> {span} ({start})')
        study = " · ".join(self.page_link(k) for k in ch["study"]) or '<span class="muted">아직 없습니다.</span>'
        # Parts of a page (gen_data.CHAPTER_PARTS): on the chapter's own page by their label, on another with its name.
        study += "".join(f' · {ext(p["url"], p["label"] if p["page"] in ch["study"] else self.pages[p["page"]]["short"] + ": " + p["label"])}'
                         for p in ch["parts"])
        # What the reader can move on the page (gen_data.CHAPTER_VIEWS).
        moves = "<br>".join(f'{esc(g["kind"])} {len(g["items"])}개: ' + " · ".join(ext(x["url"], x["label"]) for x in g["items"])
                            for g in ch["views"])
        moves = f"<dt>움직여 보기</dt><dd>{moves}</dd>" if moves else ""
        src = " · ".join(f"<code>{esc(path)}</code>" for path in [ch["src"], *ch["src_more"]])
        en = (" · ".join(f'<a href="{esc(OWN_REPOSITORY)}/tree/main/{esc(path)}" target="_blank"><code>{esc(path)}</code></a>'
                         for path in [ch["en"], *ch["en_more"]]) if ch["en"]
              else '<span class="muted">아직 없습니다.</span>')
        lab = (f'<a href="#{esc(ch["lab"]["anchor"])}">예제 {ch["lab"]["count"]}개</a>' if ch["lab"]["count"]
               else '<span class="muted">실험실 사본에 이 장의 코드가 없습니다.</span>' if ch["number"] < LAB_COPY_FROM
               else f'<span class="muted">예제 목록을 만든 2026-11-25 사본에는 없습니다. {ext(self.data["lab"]["artifact"]["url"], "실험실 사본 페이지")}에서 '
                    "여는 2026-12-02 사본에는 있습니다.</span>")
        # The textbook repository's manuscript stops at its chapter 21, the desk project that the course counts as
        # chapter 23 (gen_data.CHAPTER_BOOK).
        moved = ch["code_name"] not in (None, f'v3c{ch["number"]:02d}')
        book = (ext(ch["manuscript"], f'원고 {ch["code_name"].removeprefix("v3c")}장(예전 번호)' if moved else f'원고 {ch["number"]}장')
                + " · " + ext(ch["code"], f'교재 코드 {ch["code_name"]}') if ch["manuscript"]
                else '<span class="muted">교재 저장소에 이 장의 원고가 없습니다.</span>')
        course = f' {ch["course"]}' if ch["course"] in ("estimation", "learning", "field") else ""
        return (f'<li class="chapter" id="ch-{ch["number"]}" data-leaf>'
                f'<div class="ch-no{course}">{ch["number"]}장</div><div><h3>{esc(ch["title"])}</h3><dl class="kv">'
                f'<dt>수업</dt><dd>{esc(ch["dates"])}</dd>'
                f'<dt>교안</dt><dd>{"<br>".join(decks)}</dd>'
                f"<dt>수업 코드</dt><dd>{src}</dd>"
                f"<dt>영문 코드</dt><dd>{en}</dd>"
                f"<dt>자습</dt><dd>{study}</dd>{moves}"
                f"<dt>실험실</dt><dd>{lab}</dd>"
                f"<dt>교재</dt><dd>{book}</dd></dl></div></li>")

    def chapter_section(self) -> str:
        items = "".join(self.chapter(c) for c in self.data["chapters"])
        return section("chapters", "책 장별 자료", f'{len(self.data["chapters"])}장', f"""
  <p class="fold-note">교재는 파이썬 완전 백과사전 3권입니다. 장마다 수업 날짜, 교안, 수업 코드, 영문 코드, 자습 페이지, 실험실 예제, 원고를 모았습니다. 수업 코드는 수업 저장소 안의 폴더이고, 영문 코드는 {ext(OWN_REPOSITORY, "이 사이트의 저장소(GitHub)")} 안의 폴더입니다.</p>
  <ol class="chapters">{items}</ol>""")

    # ---------------------------------------------------------------- lab
    def lab_group(self, group: dict) -> str:
        items = []
        for e in group["examples"]:
            if e["present"]:
                stem = e["file"].rsplit("/", 1)[-1].removesuffix(".py")
                title = f' <span class="t">{esc(e["title"])}</span>' if e["title"] and e["title"] != stem else ""
                links = []
                if e["study"]:
                    page = self.pages[e["study"]["page"]]
                    links.append(ext(e["study"]["url"], page["short"], f'{page["title"]}의 실험실 블록'))
                elif self.data["lab"]["artifact"].get("in_site"):
                    # No study page shows this example in a lab block (chapter 8 on 2026-12-02): the lab copy page.
                    art = self.data["lab"]["artifact"]
                    links.append(ext(art["url"], "실험실 사본", art["title"]))
                items.append(f'<li data-leaf><code class="f">{esc(e["file"])}</code>{title}<span class="lk">{"".join(links)}</span></li>')
        serves = f'<div class="serves" data-head>교안: {esc(", ".join(group["decks"]))}</div>' if group["decks"] else ""
        book = f' <span class="meta">{esc(group["book"])}</span>' if group["book"] else ""
        return (f'<div class="lab-group" id="{esc(group["anchor"])}" data-group><h4 data-head>{esc(group["name"])}{book}</h4>'
                f'{serves}<ul class="examples">{"".join(items)}</ul></div>')

    def lab_chapter(self, chapter: dict) -> str:
        listed = sum(len(g["examples"]) for g in chapter["groups"])
        if not chapter["present"]:
            text = f'{chapter["chapter"]}: 이 사본에는 코드가 없습니다.'
            return f'<div class="lab-ch" id="{esc(chapter["anchor"])}" data-box><p class="muted" data-leaf>{esc(text)}</p></div>'
        groups = "".join(self.lab_group(g) for g in chapter["groups"] if g["present"])
        meta = f'예제 {chapter["present"]}개'
        if chapter["present"] < listed:
            meta += f' (목록 {listed}개 가운데 사본에 있는 것만)'
        if chapter["shown"] == chapter["present"]:
            meta += ", 모두 자습 페이지에 있음"
        elif chapter["shown"]:
            meta += f', 그 가운데 {chapter["shown"]}개는 자습 페이지에 있음'
        else:
            meta += ", 자습 페이지의 실험실 블록은 아직 없음"
        return (f'<div class="lab-ch" id="{esc(chapter["anchor"])}" data-box><h3>{esc(chapter["chapter"])} <span class="meta">{esc(meta)}</span></h3>'
                f"{groups}</div>")

    def lab_artifact(self) -> str:
        """The box on opening the lab copy in the browser: a page of the site (linked by its standalone url, which
        the site build turns into a site link) or, before it joined, a link-only page of the site's page list."""
        lab = self.data["lab"]
        art = lab["artifact"]
        if art.get("in_site"):
            return (f'<div class="how"><h3>이 사이트에서 열기</h3>'
                    f'<p><a href="{esc(art["url"])}">{esc(art["title"])}</a> 페이지에서 엽니다. zip 파일은 이 사이트에 없습니다. '
                    f'수업에서 받은 zip 파일(<code>{esc(lab["zip"])}</code>)이 있으면 그 페이지의 첫 화면에서 고릅니다. '
                    "파일은 그 브라우저에 보관되어, 다음부터는 바로 실험실 화면이 뜹니다. 강의실 실행 결과와 3D 장면을 보고, "
                    f'고친 코드를 다시 돌리지는 못합니다. 코드는 파일로 저장하지 못하고 복사만 합니다. {esc(lab["zip_note"])}</p></div>')
        return (f'<div class="how"><h3>Claude artifact로 열기</h3>'
                f'<p>맨 위 페이지 목록의 <a href="#site-page-{esc(art["key"])}">{esc(art["title"])}</a>이 이 실험실의 '
                "artifact 판입니다. 새 탭에서 열립니다. 첫 화면에서 수업에서 받은 zip 파일을 고르면 그 브라우저에 보관됩니다. 이 방법으로는 "
                "고친 코드를 다시 돌릴 수 없고, 강의실 실행 결과와 3D 장면만 봅니다.</p></div>")

    def lab_section(self) -> str:
        lab = self.data["lab"]
        chapters = "".join(self.lab_chapter(c) for c in lab["chapters"])
        examples = sum(c["present"] for c in lab["chapters"])
        return section("lab", "강의 코드 실험실", f'{examples}개', f"""
  <p class="fold-note">강의실 서버의 실험실을 {esc(lab["copied"])}에 통째로 복사한 사본입니다. 예제마다 강의실에서 돌린 출력과 그림이 들어 있고, 3D 실험 장면은 브라우저에서 직접 움직입니다. 예제 뒤의 링크(3장 자습, 4장 자습 등)는 이 사이트의 자습 페이지에 옮겨 둔 실험실 블록으로 갑니다. 거기서 강의실 실행 결과와 그림, 3D 재생(replay)을 봅니다. 자습 페이지에 실험실 블록이 아직 없는 예제는 링크가 이 사이트의 실험실 사본 페이지로 갑니다.</p>
  <div class="lab-how">
    {self.lab_artifact()}
  </div>
  <p class="lab-facts">사본 내용: {esc(lab["contents"])}. 강의실 실행 결과: {esc(lab["results"])}.</p>
  {chapters}""")

    # ---------------------------------------------------------------- more and sources
    def more_section(self) -> str:
        items = []
        for extra in self.data["extras"]:
            if extra["kind"] == "file":
                items.append(f'<li class="extra" data-leaf><h3>{esc(extra["name"])}</h3><p>{esc(extra["text"])}</p>{copy_path(extra["path"])}</li>')
            elif self.pages[extra["page"]]["published"]:
                page = self.pages[extra["page"]]
                items.append(f'<li class="extra" data-leaf><h3>{ext(page["url"], page["title"])}</h3><p>{esc(page["note"])}</p></li>')
        return section("more", "그 밖의 자료", f'{len(items)}개', f"""
  <p class="fold-note">수업 진도에 딸린 다른 자습 페이지입니다.</p>
  <ul class="extras">{"".join(items)}</ul>""")

    def sources(self) -> str:
        data = self.data
        # the study pages not published yet (none once every chapter page is out)
        pending = [page["short"] for page in data["pages"].values() if not page["published"]]
        pending_note = (f'\n    <li>{esc(", ".join(pending))} 페이지는 만드는 중입니다. 게시되면 이 색인에 링크를 더합니다.</li>'
                        if pending else "")
        noted = [d["label"] for d in data["days"] if d["note"]]
        own_record = (f'\n    <li>{esc(", ".join(noted))}은 수업 정리에 없는 날입니다. 날짜별 진도의 그 날짜 아래에 기록의 출처를 적었습니다.</li>'
                      if noted else "")
        plain = [d for d in data["decks"] if d.get("text_only") and not d.get("redrawn")]
        redrawn = [d for d in data["decks"] if d.get("redrawn")]
        text_only_note = (f"\n    <li>글만 옮긴 교안 {len(plain)}개는 쪽 그림 없이 PDFium, pdftotext, Ghostscript가 찾은 글을 옮겼습니다. "
                          "그 글에서 사람의 이름과 연락처는 뺐습니다.</li>" if plain else "")
        if redrawn:
            read = sum(1 for d in redrawn if d.get("read"))
            text_only_note += (f"\n    <li>다시 그린 교안 {len(redrawn)}개에는 쪽을 찍은 그림이 없습니다. 글은 PDF의 글자 층에서 옮겼습니다. "
                               f"글자 층이 없거나 깨진 교안 {read}개와 코드를 찍은 화면은 글자를 읽어(OCR) 옮겼습니다. 표와 카드는 웹의 표와 상자로, "
                               "그림과 그래프는 교안에 그려진 선과 면을 찾아 SVG로 다시 그렸습니다. 사람의 이름과 연락처는 뺐고, "
                               "사람이 찍힌 사진은 옮기지 않았습니다.</li>")
        return f"""
<footer class="sources" id="sources"><div class="wrap">
  <details class="index-fold">
  <summary><h2>출처와 메모</h2></summary>
  <ul>
    <li>한 학습자가 공부하며 만든 사이트입니다. 강사나 학교가 배포한 공식 페이지가 아닙니다. 교안의 저작권은 강사에게, 교재와 번역한 글과 사진의 저작권은 각 저작권자에게 있습니다.</li>
    <li>교재 원고의 링크는 같은 글이 있는 저장소로 갑니다. 원래 주소(playideas/python-book)는 2026-12-22에 열리지 않았습니다.</li>
    <li>코드 편집기, 3차원 그림, 실험실에 든 공개 소프트웨어의 저작권 표시와 라이선스는 <a href="licenses.txt">licenses.txt</a>에 있습니다.</li>
    <li>날짜와 진도는 수업 저장소 docs 폴더의 수업 정리({esc(data["summary_file"])})를 따랐습니다.</li>{own_record}
    <li>쪽 번호는 PDF에서 차시나 교시의 표지 쪽과 각 쪽의 제목을 읽어 찾았습니다. 교안 파일이 바뀌면 색인을 다시 만듭니다.</li>
    <li>교안 슬라이드는 PDF의 모든 쪽을 PDFium으로 그림(WebP)으로 그리고, PDF에 든 글자를 뽑아 옮긴 것입니다. 추정과 제어 1일차 보강판과 4일차 보충판은 글자가 섞인 곳과 식을 고쳐 실었습니다. 교안 파일이 바뀌면 슬라이드도 다시 만듭니다.</li>{text_only_note}
    <li>수업 정리와 수업 저장소의 파일 이름이 다른 교안이 셋 있습니다. 1일차 교안, 5일차 URDF 교안, 6일차 개선본입니다. 자세한 것은 각 교안의 메모에 있습니다.</li>
    <li>실험실 예제는 실험실 사본 zip의 수업 목록에서 읽었습니다. 실험실은 5장을 11~15차시, 6장을 16~20차시로 매깁니다. 이 색인은 책의 절 범위로 교안 차시와 짝을 지었습니다.</li>
    <li>예제의 자습 페이지 링크는 각 페이지에 든 실험실 블록을 예제 이름으로 찾아 걸었습니다.</li>{pending_note}
    <li>마지막 갱신: {esc(data["updated"])}</li>
  </ul>
  </details>
</div></footer>"""

    def render(self) -> str:
        return f"""{self.header()}
{self.bar()}
<main>
<p id="empty" class="empty-msg wrap" hidden>맞는 항목이 없습니다. 다른 말로 찾아 보세요.</p>
{self.slides_section()}
{self.days()}
{self.deck_section()}
{self.chapter_section()}
{self.lab_section()}
{self.more_section()}
</main>
{self.sources()}"""


def curated_strings(data: dict) -> list[str]:
    """Learner-facing Korean written for this page (lab example titles are quoted from the class material)."""
    out = []
    for day in data["days"]:
        for slot in day["slots"]:
            out += [slot.get("title") or "", slot.get("text") or ""]
    for deck in data["decks"]:
        out += [deck["name"], deck["note"]] + [s["topic"] for s in deck["sessions"]] + [p["label"] for p in deck["parts"]]
    for chapter in data["chapters"]:
        out += [chapter["title"], chapter["dates"]]
    for page in data["pages"].values():
        out.append(page.get("note", ""))
    for extra in data["extras"]:
        out.append(extra.get("text") or "")
    return out


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    bad = [s for s in curated_strings(data) if COPY_RULES.search(s)]
    if bad:
        sys.exit("build.py: copy rule broken (dash, exclamation mark or emoji): " + " | ".join(bad))
    template = (HERE / "page.template.html").read_text(encoding="utf-8")
    if template.count("<!--__CONTENT__-->") != 1:
        sys.exit("build.py: the template needs exactly one <!--__CONTENT__--> placeholder")
    body = Page(data).render()
    quoted = {e["title"] for c in data["lab"]["chapters"] for g in c["groups"] for e in g["examples"] if e["title"]}
    for chunk in re.findall(r">([^<]+)<", body):
        if DASHES.search(chunk) and html.unescape(chunk.strip()) not in quoted:
            sys.exit("build.py: a dash in the page text: " + chunk.strip()[:80])
    page = template.replace("<!--__CONTENT__-->", body)
    if SOLUTIONS in page:
        sys.exit("build.py: the answer-key page must not be linked")
    OUT.write_text(page, encoding="utf-8")
    links = len(re.findall(r'href="https://claude\.ai/', page))
    print(f"OK: wrote {OUT.name} ({len(page.encode('utf-8')):,} bytes), {links} links to claude.ai pages")


if __name__ == "__main__":
    main()
