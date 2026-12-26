"""Embed the English lab kit in a study page. Each page's build.py imports this module (standard library only).

    sys.path.insert(0, "C:/opt/sesac/machine-learning-self-study/self-study/robotics/lab")
    import embed
    kit = embed.Kit("04-mujoco-basics", code_href=lambda ex: "#code-" + ex["en_file"].rsplit("/", 1)[1])
    section_html += kit.block(16)          # lab block of deck session 16 (the page's deck, see PAGE_DECK)
    extras_html = kit.extras_block()       # examples with no session in that deck (helpers, extras)
    css = kit.style()                      # add to the page's <style>
    tail = kit.scripts()                   # <script> tags (kit code inlined); put them at the end of the page
    files = kit.files()                    # {published path: {"from": source path, "contentType": type}}

Every block and file is chosen from data/lessons.json, which gen_lab.py writes. The live scenes take their XML and
default numbers from the English rewrites under robotics/en (scene_sources), read when the page is built.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROBOTICS = HERE.parent
DATA = HERE / "data"
KIT_JS = ["strings.js", "engine.js", "player.js"]

# Live scenes: the English file they read, and what they need at run time.
SCENES = {
    "b10_ik2_analytic": {"en": "en/03-kinematics/b10_ik2_analytic.py", "mujoco": False, "three": False, "rng": False},
    "b15_position_kp": {"en": "en/04-mujoco-basics/b15_position_kp.py", "mujoco": True, "three": True, "rng": False},
    "b19_timestep": {"en": "en/04-mujoco-basics/b19_timestep.py", "mujoco": True, "three": True, "rng": False},
    "b09_q_effect": {"en": "en/08-kalman/b09_q_effect.py", "mujoco": False, "three": False, "rng": True},
}
CONTENT_TYPES = {".json": "application/json", ".js": "text/javascript", ".wasm": "application/wasm"}

# Every Korean word of the blocks built here (the run-time words are in strings.js).
RUN_WORDS = {
    "ok": "정상 실행", "failed": "실패", "timeout": "시간 초과", "skipped": "실행하지 않음",
    "none": "브라우저 실험(강의실 실행 기록 없음)", "missing": "실험실 사본에 파일 없음",
}
WORDS = {
    "head": "강의 코드 실험실: {session}차시 예제",
    "extras": "강의 코드 실험실: 도우미와 보충 파일",
    "deck": "슬라이드: {name} {page}쪽부터({session}차시)",
    "deck_no_page": "슬라이드: {name} {session}차시",
    "others": "{main}. 같은 예제가 나오는 다른 슬라이드: {list}.",
    "other": "{short} {page}쪽({session}차시)",
    "no_section": "보충",
    "no_english": "(영문판 없음)",
    "run": "강의실 실행: {words}",
    "seconds": "({seconds:g}초)",
    "replay": "3D 재생(replay): 강의실 실행 기록(class run), 장면 {scenes}개, 프레임 {frames}",
    "scene": "실시간 실험 장면(live scene)입니다. 스크립트가 켜져 있어야 보입니다.",
    # one sentence for every skipped example of a block that needs ROS 2 (Kit(group_skipped=True))
    "skipped_ros": "실행하지 않음({names}): ROS 2 모듈({modules})이 필요한 파일이라 강의실 서버가 실행하지 않았습니다. "
                   "실험실은 이런 파일을 Docker의 ROS 2 컨테이너에서 실행하라고 안내합니다.",
}
ROS_MODULES = re.compile(r"ROS 2 모듈\(([^)]*)\)")


class SceneSourceError(RuntimeError):
    pass


def _find(pattern: str, text: str, name: str, flags: int = re.MULTILINE) -> re.Match:
    m = re.search(pattern, text, flags)
    if not m:
        raise SceneSourceError(f"{name}: pattern not found: {pattern}")
    return m


def _numbers(text: str) -> list:
    return [float(x) if any(c in x for c in ".e") else int(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", text)]


def _xml(text: str, name: str, placeholder: str) -> str:
    xml = _find(r'^xml = """(.*?)"""', text, name, re.MULTILINE | re.DOTALL).group(1)
    if placeholder not in xml:
        raise SceneSourceError(f"{name}: the XML has no {placeholder}")
    return xml


def _b15(text: str, name: str) -> dict:
    return {"xml": _xml(text, name, "{settings}"), "placeholder": "{settings}", "defaults": {
        "target_deg": _numbers(_find(r"^target_deg = (\S+)$", text, name).group(1))[0],
        "kps": _numbers(_find(r"^for kp in \[([^\]]*)\]:", text, name).group(1)),
        "dampratio": _numbers(_find(r"""dampratio="([\d.]+)"'""", text, name).group(1))[0],
        "duration": float(_find(r"duration: float = ([\d.]+)\)", text, name).group(1)),
    }}


def _b19(text: str, name: str) -> dict:
    xml = _xml(text, name, "{dt}")
    return {"xml": xml, "placeholder": "{dt}", "defaults": {
        "dts": _numbers(_find(r"zip\(axes, \[([^\]]*)\]\)", text, name).group(1)),
        "stiffness": _numbers(_find(r'stiffness="([\d.]+)"', xml, name).group(1))[0],
        "mass": _numbers(_find(r'<geom type="sphere"[^>]*mass="([\d.]+)"', xml, name).group(1))[0],
        "x0": _numbers(_find(r"data\.qpos\[0\] = ([\d.]+)", text, name).group(1))[0],
        "duration": _numbers(_find(r"while data\.time < ([\d.]+):", text, name).group(1))[0],
    }}


def _b10(text: str, name: str) -> dict:
    links = _numbers(_find(r"^UPPER_ARM, FOREARM = (.+)$", text, name).group(1))
    targets = re.findall(r"\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)", _find(r"^for target in \[(.*)\]:$", text, name).group(1))
    return {"defaults": {"upper_arm": links[0], "forearm": links[1],
                         "targets": [[float(x), float(y)] for x, y in targets]}}


def _b09(text: str, name: str) -> dict:
    return {"defaults": {
        "r_sigma": _numbers(_find(r"^R = ([\d.]+)\*\*2", text, name).group(1))[0],
        "after": _numbers(_find(r"< 100, 1\.0, ([\d.]+)\)", text, name).group(1))[0],
        "noise_sigma": _numbers(_find(r"\.normal\(0, ([\d.]+), 200\)", text, name).group(1))[0],
        "seed": _numbers(_find(r"default_rng\((\d+)\)", text, name).group(1))[0],
        "qs": _numbers(_find(r"for \w+ in \[([^\]]*)\]:", text, name).group(1)),
    }}


# Chapter 8 has no English rewrite yet. Until R/en/08-kalman/b09_q_effect.py exists, the scene runs on these
# textbook numbers (section 8.3) and says so on the page. See STATE.md for what the chapter-8 stage must do.
PROVISIONAL = {
    "b09_q_effect": {"defaults": {"r_sigma": 0.02, "after": 0.8, "noise_sigma": 0.02, "seed": 0,
                                  "qs": [0.0, 1e-6, 1e-5, 1e-4, 1e-3]}},
}
READERS = {"b15_position_kp": _b15, "b19_timestep": _b19, "b10_ik2_analytic": _b10, "b09_q_effect": _b09}


def scene_source(scene_id: str) -> dict:
    spec = SCENES[scene_id]
    path = ROBOTICS / spec["en"]
    if not path.exists():
        if scene_id in PROVISIONAL:
            return {"file": spec["en"], "provisional": True, **PROVISIONAL[scene_id]}
        raise SceneSourceError(f"{scene_id}: {path} does not exist")
    return {"file": spec["en"], "provisional": False, **READERS[scene_id](path.read_text(encoding="utf-8"), spec["en"])}


def scene_sources() -> dict:
    return {scene_id: scene_source(scene_id) for scene_id in SCENES}


def _esc(text) -> str:
    return html.escape(str(text), quote=True)


def _script_safe(text: str, name: str) -> str:
    if re.search(r"</script|<!--", text, re.IGNORECASE):
        raise SystemExit(f"embed.py: {name} contains '</script' or '<!--' and cannot be inlined")
    return text


class Kit:
    """The lab kit for one study page. Call block() for each session section, then style(), scripts() and files()."""

    def __init__(self, folder: str, deck: str | None = None, base: str = "lab/", code_href=None, reasons=None,
                 moves=None, titles=None, sections=None, order=None, group_skipped: bool = False):
        """moves: {class file name or anchor: deck session} to place an example in another session than the
        automatic one (the first session of the deck whose book range holds the example's section).
        titles, sections: {class file name or anchor: Korean title or book section} for examples that the lab copy
        lists without a title (title null) or without a book section (helpers, supplements, book-only examples).
        reasons: {class file name or anchor: Korean sentence} replacing the reason of a failed, timed-out or skipped
        class run ("" shows none).
        order: a function of an example giving its sort key inside a block (for example the position of its code
        block on the page); without it a block keeps the order of lessons.json.
        group_skipped: say once per block, in one sentence (WORDS["skipped_ros"]), why the examples that need ROS 2
        modules were skipped, instead of repeating the reason under each of them."""
        self.lessons = json.loads((DATA / "lessons.json").read_text(encoding="utf-8"))
        info = next((f for f in self.lessons["folders"] if f["folder"] == folder), None)
        if info is None:
            raise SystemExit(f"embed.py: no lab folder {folder}")
        self.folder, self.deck, self.base = folder, deck or info["page_deck"], base
        self.code_href = code_href or (lambda example: None)
        self.reasons = reasons or {}
        self.moves = dict(moves or {})
        self.titles = dict(titles or {})
        self.sections = dict(sections or {})
        self.order = order
        self.group_skipped = group_skipped
        self.examples = [e for e in self.lessons["examples"] if e["folder"] == folder and e["present"]]
        known = {e["file"] for e in self.examples} | {e["anchor"] for e in self.examples}
        for what, table in (("moves", self.moves), ("titles", self.titles), ("sections", self.sections),
                            ("reasons", self.reasons)):
            unknown = [k for k in table if k not in known]
            if unknown:
                raise SystemExit(f"embed.py: {what} name unknown examples: {unknown}")
        self.used_recs: list[str] = []
        self.used_scenes: list[str] = []
        self.placed: set[str] = set()

    # ------------------------------------------------------------ selection
    @staticmethod
    def _pick(table: dict, e: dict):
        """The value a page gave for example e, keyed by its anchor or its class file name (None if neither)."""
        return table.get(e["anchor"], table.get(e["file"]))

    def session_of(self, e: dict) -> int | None:
        return self.moves.get(e["file"], self.moves.get(e["anchor"], e["primary"].get(self.deck)))

    def _sorted(self, examples: list) -> list:
        return sorted(examples, key=self.order) if self.order else examples

    def session_examples(self, session: int) -> list:
        return self._sorted([e for e in self.examples if self.session_of(e) == session])

    def extra_examples(self) -> list:
        return self._sorted([e for e in self.examples if self.session_of(e) is None])

    def deck_line(self, session: int, examples: list, as_html: bool = False) -> str:
        """The block's slide line. as_html: escaped HTML in which every slide reference with a page is a
        <span class="lab-deck-ref" data-deck="<deck id>" data-deck-page="<page>">; its text is the same as the
        plain line. The site build (SP/site/build_site.py) turns these spans into links to the slide viewer."""
        decks = self.lessons["decks"]
        deck = decks[self.deck]
        page = next((d["page"] for e in examples for d in e["deck_sessions"]
                     if d["deck"] == self.deck and d["session"] == session), None)
        if page is None:
            page = next((d["page"] for g in self._folder()["groups"] for d in g["deck_sessions"]
                         if d["deck"] == self.deck and d["session"] == session), None)

        def ref(text: str, deck_id: str, page_no) -> str:
            if not as_html:
                return text
            if not page_no:
                return _esc(text)
            return (f'<span class="lab-deck-ref" data-deck="{_esc(deck_id)}" data-deck-page="{int(page_no)}">'
                    f"{_esc(text)}</span>")

        main_text = (WORDS["deck"] if page else WORDS["deck_no_page"]).format(name=deck["name"], page=page,
                                                                               session=session)
        main = ref(main_text, self.deck, page)
        others = []
        for e in examples:
            for d in e["deck_sessions"]:
                key = (d["deck"], d["session"], d["page"])
                if d["deck"] != self.deck and key not in others:
                    others.append(key)
        if others:
            parts = [ref(WORDS["other"].format(short=decks[d]["short"], page=p, session=s), d, p) for d, s, p in others]
            template = _esc(WORDS["others"]) if as_html else WORDS["others"]
            return template.format(main=main, list=", ".join(parts))
        return main + "."

    def _folder(self) -> dict:
        return next(f for f in self.lessons["folders"] if f["folder"] == self.folder)

    # ------------------------------------------------------------ HTML
    def _file_html(self, e: dict, name: str) -> str:
        href = self.code_href(e) if e["en_file"] else None
        text = f'<a href="{_esc(href)}">{_esc(name)}</a>' if href else _esc(name)
        return text if e["en_file"] else f'{text} <span class="lab-note">{WORDS["no_english"]}</span>'

    def _run_html(self, e: dict) -> tuple[str, str]:
        """The run status label, and the reason paragraph for a failed, timed-out or skipped class run."""
        run = e["run"]
        words = RUN_WORDS[run["status"]]
        if run.get("seconds") is not None and run["status"] in ("ok", "failed", "timeout"):
            words += WORDS["seconds"].format(seconds=run["seconds"])
        label = f'<span class="lab-run lab-{run["status"]}">{_esc(WORDS["run"].format(words=words))}</span>'
        why = self._pick(self.reasons, e)
        if why is None:
            why = "" if self._grouped(e) else run.get("reason_ko")
        reason = f'<p class="lab-why">{_esc(why)}</p>' if why and run["status"] in ("failed", "timeout", "skipped") else ""
        return label, reason

    @staticmethod
    def _ros_modules(e: dict) -> list:
        """The ROS 2 modules a skipped class run named in its reason ([] when it was skipped for another reason)."""
        m = ROS_MODULES.search(e["run"].get("reason") or "") or ROS_MODULES.search(e["run"].get("reason_ko") or "")
        return [name.strip() for name in m.group(1).split(",")] if m else []

    def _grouped(self, e: dict) -> bool:
        """True when the block states this example's skip reason once for all (group_skipped)."""
        return (self.group_skipped and e["run"]["status"] == "skipped" and self._pick(self.reasons, e) is None
                and bool(self._ros_modules(e)))

    def _skipped_html(self, examples: list) -> str:
        """The one sentence for the grouped skipped examples of a block, or "" when there are none."""
        grouped = [e for e in examples if self._grouped(e)]
        if not grouped:
            return ""
        modules = sorted({name for e in grouped for name in self._ros_modules(e)})
        names = ", ".join(e["en_file"].rsplit("/", 1)[1] if e["en_file"] else e["file"] for e in grouped)
        text = WORDS["skipped_ros"].format(names=names, modules=", ".join(modules))
        return f'<p class="lab-why lab-why-all">{_esc(text)}</p>\n'

    def _media_html(self, e: dict, name: str) -> str:
        parts = []
        rec = e["recording"]
        if rec:
            self.used_recs.append(rec["file"])
            text = WORDS["replay"].format(scenes=rec["scenes"], frames=", ".join(str(f) for f in rec["frames"]))
            parts.append(f'<div class="lab-replay" data-lab-rec="{_esc(rec["file"])}" data-lab-name="{_esc(name)}">'
                         f'<p class="lab-wait">{_esc(text)}</p></div>')
        if e["scene"]:
            if e["scene"] not in self.used_scenes:
                self.used_scenes.append(e["scene"])
            parts.append(f'<div class="lab-scene" data-lab-scene="{_esc(e["scene"])}">'
                         f'<p class="lab-wait">{_esc(WORDS["scene"])}</p></div>')
        return "".join(parts)

    def item(self, e: dict) -> str:
        if e["anchor"] in self.placed:
            raise SystemExit(f"embed.py: {e['anchor']} is placed twice on this page")
        self.placed.add(e["anchor"])
        name = e["en_file"].rsplit("/", 1)[1] if e["en_file"] else e["file"]
        label, reason = self._run_html(e)
        title = self._pick(self.titles, e) or e["title"] or name
        section = self._pick(self.sections, e) or e["book_section"] or WORDS["no_section"]
        return (f'<li class="lab-item" id="{_esc(e["anchor"])}"><div class="lab-row">'
                f'<span class="lab-sec">{_esc(section)}</span>'
                f'<span class="lab-name">{_esc(title)}</span>'
                f'<code class="lab-file">{self._file_html(e, name)}</code>{label}</div>'
                f"{reason}{self._media_html(e, name)}</li>")

    def block(self, session: int, title: str | None = None, only: list | None = None) -> str:
        """The lab block of one deck session. only: keep just these class file names (for a demo)."""
        examples = [e for e in self.session_examples(session) if only is None or e["file"] in only]
        if not examples:
            raise SystemExit(f"embed.py: {self.folder} has no lab example for {self.deck} session {session}")
        head = title or WORDS["head"].format(session=session)
        items = "\n".join(self.item(e) for e in examples)
        return (f'<div class="lab-block" data-lab-session="{session}">\n'
                f'<p class="lab-head"><span class="lab-badge">{_esc(head)}</span></p>\n'
                f'<p class="lab-deck">{self.deck_line(session, examples, as_html=True)}</p>\n'
                f'{self._skipped_html(examples)}<ul class="lab-list">\n{items}\n</ul>\n</div>')

    def extras_block(self, title: str = WORDS["extras"]) -> str:
        examples = [e for e in self.extra_examples() if e["anchor"] not in self.placed]
        if not examples:
            return ""
        items = "\n".join(self.item(e) for e in examples)
        return (f'<div class="lab-block lab-extras">\n<p class="lab-head"><span class="lab-badge">{_esc(title)}</span></p>\n'
                f'{self._skipped_html(examples)}<ul class="lab-list">\n{items}\n</ul>\n</div>')

    # ------------------------------------------------------------ page parts
    def style(self) -> str:
        return (HERE / "lab.css").read_text(encoding="utf-8")

    def scripts(self) -> str:
        """The kit's code and the scene sources, inlined. Empty when the blocks hold no replay and no live scene."""
        if not self.used_recs and not self.used_scenes:
            return ""
        sources = {s: scene_source(s) for s in self.used_scenes}
        code = [_script_safe((HERE / name).read_text(encoding="utf-8"), name) for name in KIT_JS]
        code += [_script_safe((HERE / "scenes" / f"{s}.js").read_text(encoding="utf-8"), s) for s in self.used_scenes]
        config = {"base": self.base, "folder": self.folder}
        data = json.dumps(sources, ensure_ascii=False).replace("</", "<\\/")
        return (f'<script type="application/json" id="lab-sources">{data}</script>\n'
                "<script>\n" + "\n".join(code)
                + f"\nLabKit.boot({json.dumps(config)});\n</script>")

    def files(self) -> dict:
        out = {}

        def add(published: str, source: Path) -> None:
            if not source.exists():
                raise SystemExit(f"embed.py: {source} is missing; run gen_lab.py")
            out[self.base + published] = {"from": source.as_posix(), "contentType": CONTENT_TYPES[source.suffix]}

        for folder in sorted({rec.split("/")[1] for rec in self.used_recs}):
            add(f"rec/{folder}.json", rec_bundle(folder))
        if any(SCENES[s]["mujoco"] for s in self.used_scenes):
            add("mujoco.js", DATA / "vendor" / "mujoco.js")
            add("mujoco.wasm", DATA / "vendor" / "mujoco.wasm")
        if any(SCENES[s]["rng"] for s in self.used_scenes):
            add("rng.json", DATA / "rng.json")
        return out


def rec_bundle(folder: str) -> Path:
    """data/rec/<folder>.json: every recording of a folder in one file, {name: recording} (player.js fetches it once per page).
    Written again only when a recording changed. One file instead of up to 22: a version of the site holds 511 files."""
    members = sorted((DATA / "rec" / folder).glob("*.json"))
    if not members:
        raise SystemExit(f"embed.py: no recordings in data/rec/{folder}; run gen_lab.py")
    text = "{\n" + ",\n".join(f"{json.dumps(p.stem)}: {p.read_text(encoding='utf-8').strip()}" for p in members) + "\n}\n"
    out = DATA / "rec" / f"{folder}.json"
    if not out.exists() or out.read_text(encoding="utf-8") != text:
        out.write_text(text, encoding="utf-8", newline="\n")
    return out


def self_check() -> None:
    """python embed.py: build every page's blocks and check placement, anchors, files and the copy rules."""
    from html.parser import HTMLParser

    class Ids(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids = []

        def handle_starttag(self, tag, attrs):
            self.ids += [v for k, v in attrs if k == "id"]

    banned = re.compile("[\u2013\u2014!]|아니라")
    problems = []
    for info in json.loads((DATA / "lessons.json").read_text(encoding="utf-8"))["folders"]:
        if not info["page_deck"]:
            continue
        kit = Kit(info["folder"])
        sessions = sorted({kit.session_of(e) for e in kit.examples} - {None})
        page = "\n".join(kit.block(s) for s in sessions) + kit.extras_block() + kit.scripts()
        parser = Ids()
        parser.feed(page)
        anchors = [i for i in parser.ids if i.startswith("lab-") and i != "lab-sources"]
        if sorted(anchors) != sorted(e["anchor"] for e in kit.examples) or len(set(anchors)) != len(anchors):
            problems.append(f"{info['folder']}: anchors do not match the examples")
        text = re.sub(r"<script.*?</script>", "", page, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", "", text)
        bad = sorted({m.group(0) for m in banned.finditer(text)})
        if bad:
            problems.append(f"{info['folder']}: copy rules: {bad}")
        # the same blocks with the skip reasons grouped (group_skipped): same anchors, same copy rules
        grouped = Kit(info["folder"], group_skipped=True)
        page2 = "\n".join(grouped.block(s) for s in sessions) + grouped.extras_block()
        parser2 = Ids()
        parser2.feed(page2)
        if sorted(i for i in parser2.ids if i.startswith("lab-")) != sorted(e["anchor"] for e in kit.examples):
            problems.append(f"{info['folder']}: anchors do not match the examples (group_skipped)")
        text2 = re.sub(r"<[^>]+>", "", page2)
        bad2 = sorted({m.group(0) for m in banned.finditer(text2)})
        if bad2:
            problems.append(f"{info['folder']}: copy rules (group_skipped): {bad2}")
        files = kit.files()
        print(f"{info['folder']}: sessions {sessions}, examples {len(anchors)}, replays {len(kit.used_recs)}, "
              f"scenes {kit.used_scenes or '-'}, files {len(files)}, page part {len(page.encode('utf-8')) // 1024} KB")
    if problems:
        raise SystemExit("embed.py: " + "; ".join(problems))
    print("OK")


if __name__ == "__main__":
    self_check()
