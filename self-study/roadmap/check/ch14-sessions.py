"""What the part ch14-sessions says, held against the deck navi3, the outputs of the class code and the places it leads to
(standard library only).

    python check/ch14-sessions.py            prints what was compared; last line OK, or what differs

Every page that a row of the finder names, those between the first and the last included, has to carry the words that
stand for it here. The rows together have to cover every teaching page of the deck. The numbers of the tables have to stand
on the page of the deck beside them and, where the class code prints them, in its output. A link into our own lessons has to
carry the heading of the part it leads to; a link to another page of the site has to have its anchor.
"""
# ruff: noqa: RUF001
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
DECK = json.loads((KIT.parent / "decks" / "data" / "navi3.json").read_text(encoding="utf-8"))["pages"]
RUNS = KIT.parent / "robotics" / "en" / "14-navigation" / "outputs"
LESSON = (KIT / "lessons" / "ch14-sessions.md").read_text(encoding="utf-8")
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


def output(name: str, *words: str) -> None:
    text = (RUNS / f"{name}.txt").read_text(encoding="utf-8")
    missing = [w for w in words if w not in text]
    ok(f"output of {name}.py: {', '.join(words)[:110]}", not missing, missing)


def says(*words: str) -> None:
    missing = [w for w in words if w not in LESSON]
    ok(f"our text: {', '.join(words)[:120]}", not missing, missing)


def rows(part: str, table: int = 0) -> list[list[str]]:
    """The cells of a table under the heading with this id, without its two head lines."""
    body = LESSON.split(f"{{#ch14-sessions-{part}}}", 1)[1].split("\n### ", 1)[0]
    blocks = [b.split("\n") for b in body.split("\n\n") if b.startswith("| ")]
    return [[cell.strip() for cell in line.strip("| ").split(" | ")] for line in blocks[table][2:]]


def pages_of(cell: str) -> list[int]:
    """[8, 9] for "[8](deck:navi3#8)~[9](deck:navi3#9)"; a comma parts two places."""
    found: list[int] = []
    for place in cell.split(", "):
        ends = [int(n) for n in re.findall(r"\(deck:navi3#(\d+)\)", place)]
        found += range(ends[0], ends[-1] + 1)
    return found


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ the lead
section("lead")
deck(1, "식당 서빙 로봇이 주방에서 3번 테이블까지 간다", "21~25차시", "14장 내비게이션")
deck(2, "21 차동 구동, 옆으로 못 가는 로봇", "22 점으로 가기, 순수 추종과 스탠리", "23 비용 지도와 동적 창 방식(DWA)", "24 위치 추정과 합치기, 막혔을 때, Nav2", "25 실습: 방 안의 네 목적지 돌기")
deck(148, "25차시 부록 C-1")
ok("the deck has 148 pages", len(DECK) == 148, len(DECK))

# ------------------------------------------------------------------ the finder
section("finder")
WORDS = {7: "로봇 청소기를 뒤집어 보면", 8: "바퀴 둘 로봇의 몸", 9: "두 바퀴의 속도 차이가 방향을 만든다", 10: "평균만큼 가고, 차이만큼 돈다", 11: "차동 구동 코드", 12: "유니사이클 모델",
         13: "유니사이클 모델: 식과 코드", 14: "몸 한가운데는 유니사이클처럼", 15: "바퀴 다섯 쌍을 몸의 속도로", 16: "다섯 쌍을 2초씩", 17: "이 장 내내 쓸 MuJoCo 방", 18: "명령한 v, ω가 몸에서 나오나",
         19: "바로 왼쪽 0.5m로 옮겨 가기", 20: "비홀로노믹", 21: "현장 사례 차동 구동 로봇",
         42: "보는 곳에 따라 달리는 모양이 달라진다", 43: "경로 추종", 44: "경로 추종의 세 가지 방법", 45: "목표 쪽으로 몸을 돌리고, 멀면 빨리", 46: "점으로 가기: 코드", 47: "짧은 길과 빠른 도착",
         48: "이 제어기의 빈틈 셋", 49: "앞을 보고 걷기: 순수 추종", 50: "순수 추종: 코드", 51: "현실을 조금 넣은 달리기와 시험길", 52: "시험길: 코드", 53: "앞을 보는 거리 0.15m에서 1.2m까지",
         54: "발밑만 보면 흔들리고, 너무 멀리 보면 깎는다", 55: "스탠리의 두 항", 56: "스탠리 방법: 코드와 출력", 57: "스탠리: 앞을 보지 않고", 58: "현장 사례 경로 추종 제어기",
         72: "벽에 붙는 길과 길 위의 상자", 73: "지도에 없는 것 피하기", 74: "비용 지도와 DWA", 75: "얼마나 가기 싫은지", 76: "거리 변환 한 번에 비용 지도", 77: "비용 지도: 코드", 78: "벽에서 0.6m 떨어지면 비용 0",
         79: "비용을 따지는 A*", 80: "전역 계획과 지역 계획의 역할 분담", 81: "할 수 있는 움직임만 놓고 고르기: DWA", 82: "단계와 코드", 83: "동적 창과 멈출 수 있는 속도", 84: "창이 생각보다 좁다",
         85: "상자와 사람이 있는 길, 11번씩", 86: "현장 사례 비용 지도와 지역 계획기",
         100: "추정 오차와 막힘", 101: "내 위치, 다 왔나·막혔나, 누가 부르나", 102: "위치 추정, 판정·복구, 행동 트리", 103: "로봇은 추정한 위치를 따라간다", 104: "제어기에 줄 포즈를 만든다",
         105: "오도메트리와 EKF", 106: "odom 좌표와 map 좌표", 107: "도착 판정과 진척 감시", 108: "도착했나·막혔나를 코드로", 109: "속도가 아니라 기준점에서", 110: "막혔으면: 복구 행동",
         111: "Nav2의 구조와 이 장의 부품", 112: "행동 트리가 서버들을 부른다", 113: "현장 사례 TurtleBot 4",
         128: "네 목적지와 지도에 없는 것", 129: "0.1초마다 도는 내비게이션 고리", 130: "장애물 층", 131: "목적지 하나까지 (1)", 132: "목적지 하나까지 (2)", 133: "네 목적지에 모두 도착",
         134: "다시 계획과 문 지나기", 135: "길이 모두 막히면", 136: "포기는 실패가 아니라 정직한 보고", 137: "배달 로봇"}
SESSIONS = {"21": range(7, 22), "22": range(42, 59), "23": range(72, 87), "24": range(100, 114), "25": range(128, 138)}
finder = rows("map")
covered: dict[str, list[int]] = {}
for session, topic, places, _ in finder:
    pages = pages_of(places)
    missing = [p for p in pages if WORDS.get(p, "\0") not in text_of(p)]
    ok(f"{session}: {topic[:44]}: pages {pages[0]} to {pages[-1]}, {len(pages)} read", not missing, [(p, text_of(p)[:60]) for p in missing])
    ok("and they belong to that session", all(p in SESSIONS[session] for p in pages), (session, pages))
    covered.setdefault(session, []).extend(pages)
for session, wanted in SESSIONS.items():
    ok(f"{session}: every teaching page has one row", sorted(covered.get(session, [])) == list(wanted), sorted(set(wanted) ^ set(covered.get(session, []))))
    first = wanted[0] - {"21": 2}.get(session, 1)
    deck(first, f"{session}차시", "학습 목표")

# ------------------------------------------------------------------ the pages to open again
section("pages to open again")
again = LESSON.split("직접 실행은 ", 1)[1].split("\n", 1)[0]
practice, rest = again.split("확인 문제는 ", 1)
quiz, rest = rest.split("한 장으로 줄인 정리는 ", 1)
sums, day = rest.split("이고, 하루 전체", 1)
for name, cell, head in (("practice", practice, "직접 실행"), ("quiz", quiz, "확인 문제"), ("summary", sums, "정리")):
    found = [int(n) for n in re.findall(r"#(\d+)\)", cell)]
    ok(f"{name}: one page for each of the five sessions", len(found) == 5, found)
    for session, page in zip(SESSIONS, found, strict=True):
        ok(f"page {page}: {session}차시 {head}", f"{session}차시" in text_of(page) and head in text_of(page), text_of(page)[:80])
ok("the day's summary", re.findall(r"#(\d+)\)", day) == ["141"] and text_of(141).startswith("5일차 정리"), day)

# ------------------------------------------------------------------ the numbers
section("session 21")
deck(15, "왼 4, 오른 8 → v 0.30m/s, ω 0.769rad/s, 회전 반지름 0.390m")
output("b01_wheel_speeds", "0.30", "0.769", "0.390")
deck(18, "몸 v 0.304, ω 0.491", "옆 속도 최대 0.0099m/s")
output("b02_mujoco_check", "0.304", "0.491", "0.0099")
deck(20, "두 방법 모두 6초")
deck(17, "보조 바퀴를 바퀴와 같은 높이(-0.03)로 달았더니 바퀴는 0.3m/s어치 도는데 몸 은 0.1m/s", "4mm", "바퀴 엔코더로는 알 수 없는 미끄러짐")
says("\\(v\\) 0.30m/s, \\(\\omega\\) 0.769rad/s, 반지름 0.390m", "0.304m/s, 0.491rad/s", "가장 클 때 0.0099m/s", "두 방법 모두 6초", "로봇은 0.1m/s로 갔습니다", "4mm 올려")

section("session 22")
deck(68, "그냥 가기 : 5.4초/2.02m, 5.5초/2.07m", "방향만큼 줄이기 : 5.4초/2.02m, 5.2초/1.55m", "먼저 돌고 가기 : 5.5초/2.01m, 5.9초/1.37m", "(−1.0, 1.0)")
output("b04_go_to_goal", "2.07", "1.55", "1.37")
ok("our table of the goal behind the robot", [r[1:] for r in rows("22", 0)] == [["5.5초", "2.07m"], ["5.2초", "1.55m"], ["5.9초", "1.37m"]], rows("22", 0))
RUNS_22 = [("0.15m", "25.7초", "0.015m", "0.081m"), ("0.30m", "25.3초", "0.016m", "0.061m"), ("0.60m", "23.6초", "0.052m", "0.155m"), ("1.20m", "20.2초", "0.137m", "0.500m")]
for ahead, seconds, mean, most in RUNS_22:
    deck(68, f"앞을 보는 거리 {ahead}: 걸린 시간 {seconds}, 옆 오차 평균 {mean}, 최대 {most}")
    output("b05_pure_pursuit", f"look-ahead {ahead[:-1]} m: time {seconds[:-1]} s, cross-track error mean {mean[:-1]} m, max {most[:-1]} m")
deck(56, "걸린 시간 27.3초, 옆 오차 평균 0.037m, 최대 0.199m")
output("b05_pure_pursuit", "Stanley (k=2)    : time 27.3 s, cross-track error mean 0.037 m, max 0.199 m")
ok("our table of the trial path", [tuple(r[1:]) for r in rows("22", 1)] == [r[1:] for r in RUNS_22] + [("27.3초", "0.037m", "0.199m")], rows("22", 1))
deck(68, "v 0.4m/s, 바퀴 지연 0.15초")
deck(51, "곧은길 3m → 직각 모퉁이 → 물결")

section("session 23")
deck(78, "0.3m 92", "0.4m 34", "0.5m 12", "0.6m 0", "0.1, 0.2m 253")
output("b07_costmap", "92", "34", "12")
ok("our table of the costs", rows("23")[0][1:] == ["92", "34", "12", "0"], rows("23"))
deck(75, "254 치명(lethal)", "253 내접(inscribed)")
deck(96, "비용 무게 0: 길이 5.87m, 장애물까지 최소 0.18m", "비용 무게 3: 길이 5.99m, 장애물까지 최소 0.38m", "후보 105개 중 버린 것 56개", "v 0.400m/s, ω -0.300rad/s", "11번 중 부딪힘 11번", "11번 중 부딪힘 1번", "그 순간 로봇 속도 0.00m/s")
output("b08_astar_cost", "5.87", "5.99", "0.18", "0.38")
output("b09_dwa_fan", "105", "56", "0.400", "-0.300")
ok("2 % longer, twice the clearance", round(100 * (5.99 / 5.87 - 1)) == 2 and round(0.38 / 0.18) == 2)
deck(79, "2% 더 돌고 여유를 두 배로")
deck(80, "자주 (1초에 10~20번)")
deck(82, "가속 한계 안의 후보", "1.5초")
deck(85, "순수 추종은 11번 모두, DWA는 1번 부딪혔다", "장애물이 멈춰 있다고 본다(정적 가정)")
says("5.87m에서 5.99m로 2% 늘었습니다", "0.18m에서 0.38m로 두 배", "후보 105개 가운데 부딪히거나 너무 가까이 스치는 56개를", "11번 모두 부딪혔고, DWA는 1번", "로봇이 멈춰 있을 때였습니다")

section("session 24")
deck(103, "추정이 왼쪽으로 0.3m 틀리면 오른쪽 0.3m를 달리며")
deck(120, "참 포즈 : 실제 옆 오차 평균 0.023m, 최대 0.087m, 끝점에서 0.050m 빗나감", "끝점에서 1.039m 빗나감", "끝점에서 0.074m 빗나감")
output("b11_follow_estimate", "0.050", "1.039", "0.074")
ok("our table of the end errors", [r[1] for r in rows("24")] == ["0.050m", "1.039m", "0.074m"], rows("24"))
deck(107, "위치 0.25m", "10초 안에 0.5m")
deck(109, "3초에 0.3m 가고 꼼지락거린 로봇을 10.1초에 '막혔다'고 알렸다")
output("b12_progress", "10.1")
deck(110, "뒤로 물러서기", "제자리에서 돌기", "비용 지도 지우기", "기다리기", "포기하고 알리기")
deck(111, "계획기 서버", "제어기 서버", "행동 서버")
says("0.25m 안에 들어오면 도착", "10초 동안 0.5m 밖으로", "10.1초에 막혔다고", "뒤로 물러서기, 제자리에서 돌기, 비용 지도 지우기, 기다리기")

section("session 25")
deck(129, "재기 → 지도 갱신 → 도착 판정 → 다시 계획 → 복구 → 명령")
deck(133, "75.5초, 충돌 0번", "나 (8.5, 6.8) 예 31.5초 0.12m 0번")
deck(134, "폭 0.8m 문을 지름 0.36m 로봇이", "양쪽 0.22m")
deck(135, "11.1초에 비로소 길이 없음을 안다")
deck(136, "21.8초에 포기", "물러서고 돌기 세 번")
output("b15_blocked", "11.1", "21.8")
output("b14_navigate", "yes", "0.12 m")
ok("our table of the last session", [r[1:3] for r in rows("25")] == [["75.5초", "75.2초"], ["0번", "0번"], ["0.12m", "0.12m"], ["11.1초", "11.1초"], ["21.8초", "21.8초"]], rows("25"))
total = float(re.search(r"Total: ([\d.]+) s", (RUNS / "b14_navigate.txt").read_text(encoding="utf-8"))[1])
ok("another computer gave a third value for the round, within 0.3 s of the deck", abs(total - 75.5) < 0.31, total)
ok("room on both sides of the door", abs((0.8 - 0.36) / 2 - 0.22) < 1e-9)
deck(137, "길 건너기 판단")

section("signs and questions")
deck(10, "/ L")
deck(11, "바퀴_간격 = 0.26", "바퀴_반지름 = 0.05")
deck(55, "경로 방향 − 내가 보는 방향")
deck(49, "곡률 2 sin α / d")
ok("4 rad/s on a wheel of 0.05 m", abs(4 * 0.05 - 0.2) < 1e-12)
left, right = 2 * 0.05, 10 * 0.05
ok("question 1: 0.1 and 0.5 m/s, 0.3 m/s, 1.54 rad/s, twice the turn of 4 and 8 rad/s",
   abs(left - 0.1) + abs(right - 0.5) + abs((left + right) / 2 - 0.3) < 1e-12 and round((right - left) / 0.26, 2) == 1.54 and abs((right - left) / (8 * 0.05 - 4 * 0.05) - 2) < 1e-12)

# ------------------------------------------------------------------ where the links lead
section("links")
ANCHORS = {key: {a["id"]: a["heading"] for a in value["anchors"]} for key, value in json.loads((KIT.parent / "site" / "anchors.json").read_text(encoding="utf-8")).items()}
HEADINGS: dict[str, str] = {}
for name in ("path-tracking", "driving-stack", "ch14-sessions", "path-planning"):
    lesson = (KIT / "lessons" / f"{name}.md").read_text(encoding="utf-8")
    HEADINGS[name] = re.search(r"^title: (.+)$", lesson, re.MULTILINE).group(1)
    HEADINGS |= {i: title for title, i in re.findall(r"^#{3,4} (.+?) \{#([\w-]+)\}$", lesson, re.MULTILINE)}
for label, name, part in re.findall(r"\[([^\]]+)\]\(lesson:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    heading = HEADINGS.get(f"{name}-{part}" if part else name, "")
    ok(f"{name}{'#' + part if part else ''}: {label}", bool(heading) and re.sub(r"\([^)]*\)", "", label) in heading, heading)
for label, part in re.findall(r"\[([^\]]+)\]\(#([\w-]+)\)", LESSON):
    ok(f"#{part}: {label}", label in HEADINGS.get(part, ""), HEADINGS.get(part))
PLACES = {"dwa#rollout": "1.5초 굴려 보기", "dwa#window": "그림 다시 그리기: 동적 창", "dwa#loop": "한 주기씩 돌려 보기", "ch4#s16": "모터로 관절을", "ch8#s4": "확장 칼만 필터", "ch8#s5": "얼음판 바퀴 로봇",
          "ch11#s11-2": "오도메트리", "ch11#s13-7": "실제 SLAM 도구", "ch11#slam12-12": "slam_toolbox", "ch13#s16-3": "로봇만큼 두껍게", "ch13#s18-3": "거리장", "ch13#s17-4": "A*", "hbkb#t-nav2": "Nav2", "ch1#closed-loop": "닫힌 고리"}
for label, key, anchor in re.findall(r"\[([^\]]+)\]\(page:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    place = f"{key}#{anchor}" if anchor else key
    ok(f"page {place}: {label}", key in ANCHORS and (not anchor or PLACES.get(place, "\0") in ANCHORS[key].get(anchor, "")), ANCHORS.get(key, {}).get(anchor))
for word, page, where in (("비용 지도(costmap)", "robotics/ch13/page/ch13.html", "s18-3"),):
    html = (KIT.parent / page).read_text(encoding="utf-8")
    start = html.index(f'id="{where}"')
    ok(f"{page} explains {word} under #{where}", word in re.sub(r"<[^>]+>", "", html[start:html.index('id="s18-5"', start)] if 'id="s18-5"' in html[start:] else html[start:start + 40000]))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
