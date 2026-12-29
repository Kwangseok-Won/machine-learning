"""What the part ch15-sessions says, held against the deck learn1b, the manuscript and the places it leads to
(standard library only).

    python check/ch15-sessions.py            prints what was compared; last line OK, or what differs

Every page that a row of the finder names, those between the first and the last included, has to carry the words that
stand for it here. The rows together have to cover every teaching page of the deck. A link into our own lessons has to
carry the heading of the part it leads to; a link to another page of the site has to have its anchor.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
DECK = json.loads((KIT.parent / "decks" / "data" / "learn1b.json").read_text(encoding="utf-8"))["pages"]
LESSON = (KIT / "lessons" / "ch15-sessions.md").read_text(encoding="utf-8")
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def text_of(page: int) -> str:
    return re.sub(r"\s+", " ", DECK[page - 1]["text"])


def deck(page: int, *words: str) -> None:
    missing = [w for w in words if w not in text_of(page)]
    ok(f"deck page {page}: {', '.join(words)[:110]}", not missing, missing)


def rows(part: str) -> list[list[str]]:
    """The cells of the table under the heading with this id, without its two head lines."""
    body = LESSON.split(f"{{#ch15-sessions-{part}}}", 1)[1].split("\n### ", 1)[0]
    lines = [line for line in body.split("\n") if line.startswith("| ")]
    return [[cell.strip() for cell in line.strip("| ").split(" | ")] for line in lines[2:]]


def pages_of(cell: str) -> list[int]:
    """[8, 9] for "[8](deck:learn1b#8)~[9](deck:learn1b#9)"; a comma parts two places."""
    found: list[int] = []
    for place in cell.split(", "):
        ends = [int(n) for n in re.findall(r"\(deck:learn1b#(\d+)\)", place)]
        found += range(ends[0], ends[-1] + 1)
    return found


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ the lead
section("lead")
deck(1, "1일차", "물건을 잡고 옮기기", "1~5차시")
deck(4, "본다(3차시)", "쥔다(1·2차시)", "옮긴다(4차시)", "놓는다(4·5차시)")
deck(6, "1차시 그리퍼 2차시 마찰 원뿔 3차시 잡는 자세 4차시 경로·센서·힘 5차시 상태 기계")
deck(92, "상태 기계 한 번에 한 단계에만 있고, 조건이 맞으면 다음 단계로 넘어가는 구조")
deck(103, "첫 시도에 성공: 18/20, 다시 시도까지 성공: 20/20", "평균 10.4mm, 가장 클 때 20.7mm", "위치 1cm, 요 5도 틀리게", "표준편차(σ)")  # noqa: RUF001
ok("the lead carries these numbers", all(w in LESSON for w in ("첫 시도에 18번", "평균 10.4mm, 가장 멀 때 20.7mm")))

# ------------------------------------------------------------------ the finder
section("finder")
WORDS = {8: "밀기와 잡아 옮기기는 무엇이 다를까", 9: "일곱 문제로 쪼개진다", 10: "손의 생김새 세 가지", 11: "세 가지 손", 12: "평행 집게는 어떻게 생겼나", 13: "MuJoCo 평행 집게", 14: "센서는 집게 어디에 있나",
         15: "손목 센서 자리", 16: "팔 없이 집게만: 시험대", 17: "집게만 시험하는 무대", 18: "묶으면 가운데", 19: "두 손가락을 묶는 이유", 20: "벌리고, 쥐고, 들어 올리기", 21: "세 가지 손의 실제 제품",
         27: "상자를 붙잡는 힘", 28: "미끄러지지 않을 조건", 29: "b03_min_force.py", 30: "미끄러짐을 재는 방법", 31: "식이 맞는지 시험대로", 32: "경계는 식대로", 33: "원뿔 안이면 붙어 있다", 34: "마찰 원뿔: 화살표가",
         35: "접촉 힘을 한 방향으로 모으기", 36: "패드마다 힘을 세계 좌표로 모으면", 37: "아주 세게 쥐면 되지 않나", 38: "안전율", 45: "관절 6개 + 집게", 46: "6자유도 팔에 집게 달기", 47: "두 계산이 같은 점을 가리키나",
         48: "순기구학과 맞나", 49: "팔은 자기 무게에 처진다", 50: "gravcomp의 정체", 51: "집는 자세는 세 가지를 정하면 끝", 52: "집는 자세: 가운데, 아래로, 좁은 쪽", 53: "요는 둘 중 덜 도는 쪽", 54: "두 후보를 직접 풀어 보면",
         55: "10cm 위에서 수직으로", 56: "닿는지 확인하고, 10cm 위에서", 57: "카메라가 본 것에서 상자의 방향까지", 58: "깊이를 점으로", 59: "긴 변 찾기", 60: "크기를 알려 주지 않았는데도", 61: "만들고, 거르고, 점수 매기기",
         62: "3D 카메라로 잡을 곳 찾기", 69: "작업 공간과 관절 공간", 70: "두 가지 길 만들기", 71: "관절을 곧게 잇는 길", 72: "손끝은 휜다", 73: "작업 공간 직선", 74: "잡았나: 세 가지 경우", 75: "두 손가락 접촉 + 너비", 76: "잡았나: 실행 결과",
         77: "손목으로 무게와 치우침 알기", 78: "손목 힘·토크 센서", 79: "탁자 높이를 1cm 틀리면", 80: "위치 제어는 고집이 세다", 81: "kp만큼 누르고, 닿으면 멈추면", 82: "힘·토크 센서와 힘 제어", 90: "상태 기계 그림", 91: "순서도를 표로",
         92: "코드 지도", 93: "단계는 Enum", 94: "바꾸기 (1/2)", 95: "바꾸기 (2/2)", 96: "0.01초마다 묻는 순서", 97: "실패 조건을 먼저", 98: "판단 (2/2)", 99: "0.01초마다 도는 고리", 100: "제어 주기 고리", 101: "한 번 실행",
         102: "한 번의 집고-놓기", 103: "스무 번", 104: "놓인 오차는 왜 길이 방향만 남나", 105: "실패 하나 뜯어보기", 106: "손가락이 윗면에 걸리는 순간", 107: "20번 중 2번은 어디서 왔나", 108: "왜 20번 중 2번이고", 109: "장애물이 있으면 돌아가는 길을",
         110: "MoveIt: 장애물 피하기", 111: "MoveIt 안에서 일어나는 일", 112: "행동 트리(behavior tree)", 120: "신경망", 121: "학습으로 잡을 곳 찾기", 122: "후보 만들기", 123: "잡기 계획과 작업 계획 도구", 124: "흡착 컵은 어떻게 붙드나",
         125: "흡착 그리퍼의 힘 계산", 126: "촉각 손끝은", 127: "손끝 촉각 센서"}
SESSIONS = {"1": range(8, 22), "2": range(27, 39), "3": range(45, 63), "4": range(69, 83), "5": range(90, 113), "부록 A": range(120, 122), "부록 B": range(122, 124), "부록 C": range(124, 126), "부록 D": range(126, 128)}
finder = rows("map")
covered: dict[str, list[int]] = {}
for session, topic, places, _ in finder:
    session = f"{session} {topic[0]}" if session == "부록" else session          # 부록 A to D, each with its row
    pages = pages_of(places)
    missing = [p for p in pages if WORDS.get(p, "\0") not in text_of(p)]
    ok(f"{session}: {topic[:44]}: pages {pages[0]} to {pages[-1]}, {len(pages)} read", not missing, missing)
    ok("and they belong to that session", all(p in SESSIONS[session] for p in pages), (session, pages))
    covered.setdefault(session, []).extend(pages)
for session, wanted in SESSIONS.items():
    ok(f"{session}: every teaching page has a row", sorted(set(covered.get(session, []))) == list(wanted), sorted(set(wanted) - set(covered.get(session, []))))
twice = sorted({p for pages in covered.values() for p in pages if pages.count(p) > 1})
ok("only pages 80 and 81 stand in two rows (they press and they stop)", twice == [80, 81], twice)
deck(80, "그 자리에 멈춤", "무게 절반이 탁자로 넘어갔다")
deck(81, "가드 이동(guarded move)")
for page, name in ((7, "그리퍼: 로봇의 손"), (26, "잡기의 물리: 마찰 원뿔"), (44, "잡는 자세 고르기"), (68, "경로, 센서, 부드럽게 내려놓기"), (89, "집고-놓기를 상태 기계로")):
    deck(page, name, "학습 목표")

# ------------------------------------------------------------------ the pages to open again
section("pages to open again")
HEADS = ("정리", "직접 실행", "확인 문제", "수식 풀이")
for session, *places in rows("deck"):
    for cell, head in zip(places, HEADS, strict=True):
        for page in pages_of(cell):
            good = f"{session}차시" in text_of(page) and head in text_of(page) and (head != "확인 문제" or text_of(page).startswith("Q "))
            ok(f"page {page}: {session}차시 {head}", good, text_of(page)[:80])
for page, part in ((117, "1/3"), (118, "2/3"), (119, "3/3")):
    deck(page, f"용어 사전 ({part})")
BOOK = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["book"]["chapters"]["15"]["sections"]
TOPIC = {"15.1": "그리퍼", "15.2": "마찰 원뿔", "15.3": "잡는 자세", "15.4": "직선", "15.5": "잡았는지", "15.6": "내려놓기", "15.7": "상태 기계", "15.8": "집고 놓기"}
for place, word in TOPIC.items():
    ok(f"section {place} of the manuscript: {word}", word in BOOK[place] and f"(book:{place})" in LESSON, BOOK.get(place))
deck(2, "15장 들어가며, 15.1", "15.4 ~ 15.6", "15.7 ~ 15.10")
deck(110, "15.9 MoveIt")
ok("the public manuscript has no section on MoveIt; its 15.9 sums the chapter up", BOOK["15.9"].startswith("정리") and "15.10" not in BOOK and not any("MoveIt" in t for t in BOOK.values()), BOOK["15.9"])

# ------------------------------------------------------------------ where the links lead
section("links")
ANCHORS = {key: {a["id"] for a in value["anchors"]} for key, value in json.loads((KIT.parent / "site" / "anchors.json").read_text(encoding="utf-8")).items()}
HEADINGS: dict[str, str] = {}
for name in ("grasping", "classical-pick", "impedance-control", "motion-planning", "path-planning"):
    lesson = (KIT / "lessons" / f"{name}.md").read_text(encoding="utf-8")
    HEADINGS[name] = re.search(r"^title: (.+)$", lesson, re.MULTILINE).group(1)
    HEADINGS |= {i: title for title, i in re.findall(r"^#{3,4} (.+?) \{#([\w-]+)\}$", lesson, re.MULTILINE)}
for label, name, part in re.findall(r"\[([^\]]+)\]\(lesson:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    heading = HEADINGS.get(f"{name}-{part}" if part else name, "")
    ok(f"{name}{'#' + part if part else ''}: {label}", re.sub(r"\([^)]*\)", "", label) in heading, heading)
for label, key, anchor in re.findall(r"\[([^\]]+)\]\(page:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    ok(f"page {key}{'#' + anchor if anchor else ''}: {label}", key in ANCHORS and (not anchor or anchor in ANCHORS[key]))
row = next(r for r in finder if "행동 트리" in r[1])
ok("the row on behaviour trees leads to the page that keeps the term", "(page:hbkb)" in row[3] and any(t["en"] == "behavior tree" and "행동 트리" in t["ko"] for family in json.loads((KIT.parent / "hbkb" / "terms.json").read_text(encoding="utf-8"))["families"] for t in family["terms"]))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
