"""What the part ch18-sessions says, held against the deck and against our own runs of the class code (standard library
only).

    python check/ch18-sessions.py            prints what was compared; last line OK, or what differs

Two kinds of numbers stand in the part: "class" from the deck learn4 (looked up here on the page that the part names) and
"here" from check/class_runs.txt, which holds what the scripts of the class printed on the computer of 2026-12-23.
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
DECK = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
LESSON = (KIT / "lessons" / "ch18-sessions.md").read_text(encoding="utf-8")
RUNS = (HERE / "class_runs.txt").read_text(encoding="utf-8")
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    ok(f"{what}: {value:.6g} (written {want:g})", abs(value - want) <= tolerance, value)


def slide(page: int) -> str:
    return re.sub(r"\s+", " ", DECK[page - 1]["text"])


def deck(page: int, *words: str) -> None:
    missing = [w for w in words if w not in slide(page)]
    ok(f"deck page {page}: {', '.join(words)[:110]}", not missing, missing)


def row(*start: str) -> list[str]:
    """The cells of the one table row of the part whose first cells are these."""
    begin = "| " + " | ".join(start) + " |"
    found = [line for line in LESSON.split("\n") if line.startswith(begin)]
    ok(f"one table row starts with {' | '.join(start)}", len(found) == 1, len(found))
    return [cell.strip() for cell in found[0].strip("| ").split(" | ")] if found else [""] * 9


def run(name: str) -> str:
    """What one script of the class printed here."""
    found = re.search(rf"^\[{name}\]\n(.+?)(?=^\[|\Z)", RUNS, re.MULTILINE | re.DOTALL)
    ok(f"class_runs.txt has {name}", found is not None)
    return found.group(1) if found else ""


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ the finder
section("the finder")
WORDS = {"규칙, 보상, 시범: 일을 가르치는 세 길": (4, "일을 가르치는 세 번째 길"), "관측과 행동의 짝, 에피소드, 정책": (5, "정책"), "시연을 얻는 세 가지 길": (5, "원격 조작"),
         "관측 13칸과 행동 7칸, 시연 250개": (6, "관측 13칸, 행동 7칸"), "지금 상태만 보고 답하는 전문가": (7, "지금 상태만 보고 답하는 전문가"), "학습과 검증으로 나누기": (11, "에피소드 단위로 나누기"),
         "LeRobot 데이터셋의 짜임새": (12, "LeRobot 데이터셋의 짜임새"), "행동 복제의 신경망과 손실": (17, "MSE"), "손실과 성공률": (18, "성공률 100%"), "필요한 시연의 수": (19, "시연은 몇 개나 필요할까"),
         "0.2도의 흔들림과 오차 누적": (20, "0.2도 흔들렸을 뿐인데"), "DAgger": (23, "DAgger: 정책이 간 곳에서"), "흔들며 시연하기": (25, "흔들며 시연하기"), "갈림길에서 평균을 내는 정책": (30, "평균"),
         "혼합 가우시안과 확산 정책": (31, "혼합 가우시안"), "행동 덩어리와 갈팡질팡": (32, "갈팡질팡"), "카메라 사진을 관측으로": (34, "카메라 사진을 관측으로"),
         "SO-101로 모으고 배우고 실행하기": (35, "LeRobot과 SO-101로"), "myCobot으로 직접 교시": (36, "myCobot으로 직접 교시"), "흔들리는 팔에서 견준 네 정책": (38, "흔들리는 팔로 집고 놓기")}
LAST = {9: "전문가 · 예제 v3c18/b02", 10: "시연 250번 모으기", 22: "공변량 이동", 24: "DAgger 결과", 33: "네 정책 비교", 37: "18.10 장비 없이 먼저", 39: "실패 하나 뜯어보기"}
cited: dict[str, set[int]] = {}                                    # part of the page -> the pages of learn4 it links to
for path in sorted((KIT / "lessons").glob("*.md")):
    part = ""
    for line in path.read_text(encoding="utf-8").split("\n"):
        part = m.group(1) if (m := re.match(r"#{3,4} .+? \{#([\w-]+)\}", line)) else part
        cited.setdefault(part, set()).update(int(n) for n in re.findall(r"deck:learn4#(\d+)", line))
UNDER = {"dagger-loop": ("dagger-aggregation",), "dagger-iterations": ("dagger-rollouts",)}      # the smaller headings below
rows = re.findall(r"^\| (1[678]) \| (.+?) \| (.+?) \| (.+?) \|$", LESSON, re.MULTILINE)
ok("the finder has 20 rows, one for each topic", [topic for _, topic, *_ in rows] == list(WORDS), len(rows))
for session, topic, pages, places in rows:
    page, word = WORDS.get(topic, (1, "?"))
    numbers = [int(n) for n in re.findall(r"deck:learn4#(\d+)", pages)]
    ok(f"{topic}: page {page} says {word}", numbers[0] == page and word in slide(page), (numbers, slide(page)[:90]))
    ok(f"{topic}: the pages belong to session {session}", all(f"{session}차시" in slide(n) for n in numbers), numbers)
    for n in numbers[1:]:
        deck(n, LAST[n])
    parts = [f"{a}-{b}" for a, b in re.findall(r"lesson:([\w-]+)#([\w-]+)", places)]
    both = {n for p in parts for q in (p, *UNDER.get(p, ())) for n in cited.get(q, ())}
    span = set(range(numbers[0], numbers[-1] + 1))
    ok(f"{topic}: a place on this page takes up one of these slides", not parts or bool(span & both) or topic == "손실과 성공률", (parts, sorted(both)))
for page in (13, 26, 40):
    deck(page, "직접 실행 10분")
for page in (14, 27, 41):
    deck(page, "확인 문제")
for page, session in ((15, 16), (28, 17), (42, 18)):
    deck(page, f"{session}차시 정리")
deck(2, "16 모방 학습의 시작", "18 답이 여럿인 시연")

# ------------------------------------------------------------------ session 16
section("session 16")
deck(4, "셔츠 개기의 규칙은?", '"깔끔하게"를 숫자로?', "15장: 집고 놓기 상태 기계", "17장: 강화 학습", "18장: 모방 학습")
deck(6, "0.02초마다 행동 하나 (50Hz)")
near("a step in seconds", 1 / 50, 0.02, 0)
deck(7, "지금 몇 번째 칸인가", "아무 상태에서나 물어")
cells = row("상자를 집어 놓고 물러나기까지")
deck(8, "끝: 257걸음, 성공 True")
ok("257 steps, class and here", cells[1] == cells[2] == "257걸음" and "257 steps, success" in run("b01"), cells)
cells = row("50걸음에 상자를 5cm 옮겼을 때")
deck(9, "환경.걸음 == 50", "[-0.03, 0.04]", "293걸음, 성공 True")
near("how far the box is moved, in cm", 100 * math.hypot(0.03, 0.04), 5, 1e-9)
ok("293 steps, class and here", cells[1] == cells[2] == "293걸음에 성공" and "293 steps, success" in run("b02"), cells)
cells = row("시연 250개의 길이")
deck(10, "(60222, 13)", "에피소드 250개")
ok("60,222 steps, class and here", cells[1] == cells[2] == "60,222걸음" and "60222 steps in 250 demonstrations" in run("b03"), cells)
deck(11, "시연 10개로 학습한 정책의 손실", "검증 0.008 → 실제 0.028", "검증 0.057, 실제 0.044")
leak = dict(re.findall(r"^(steps shuffled|whole episodes): .*validation (\d\.\d+), new demonstrations", run("b04"), re.MULTILINE))
real = dict(re.findall(r"^(steps shuffled|whole episodes): .*new demonstrations (\d\.\d+)", run("b04"), re.MULTILINE))
for name, start, want in (("steps shuffled", "걸음을 섞어 나눈 검증 손실 → 처음 보는 시연의 손실", "0.008 → 0.028"), ("whole episodes", "에피소드째로 나눈 검증 손실 → 처음 보는 시연의 손실", "0.057 → 0.044")):
    cells = row(start)
    ok(f"{name}: class {want}, here {leak.get(name)} → {real.get(name)}", cells[1] == want and cells[2] == f"{leak.get(name)} → {real.get(name)}", cells)

# ------------------------------------------------------------------ session 17
section("session 17")
near("0.004 rad in degrees", math.degrees(0.004), 0.23, 0.005)
near("at the end of an arm of 0.5 m, in mm", 1000 * 0.5 * 0.004, 2, 1e-9)
deck(20, "0.004rad(0.23도)", "2mm쯤", "0.002에서 62%, 0.004부터 0%", "전문가는 0.006까지 모두 성공")
deck(18, "성공률: 100%", "0.0031")
deck(19, "5 13칸 0.0667 50%", "10 13칸 0.0297 98%", "25 13칸 0.0048 100%", "200 10칸 0.0041 94%", "손가락 사이에 상자가 들어왔나")
size = {(n, k): (loss, rate) for n, k, loss, rate in re.findall(r"^(\d+) demonstrations, (\d+) numbers: validation loss (\d\.\d+), success (\d+)%", run("b06"), re.MULTILINE)}
for count, want in (("5", "50%"), ("10", "98%"), ("25", "100%")):
    cells = row(f"깨끗한 시연 {count}개", "없음")
    ok(f"{count} demonstrations: class {want}, here {size.get((count, '13'))}", cells[2] == want and cells[3] == f"{size.get((count, '13'), ('', '?'))[1]}%", cells)
cells = row("깨끗한 시연 200개", "없음")
ok("200 demonstrations: 100 % in the class and here", cells[2] == cells[3] == "100%" and "success 100%" in run("b05"), cells)
shaking = {a: (e, b) for a, e, b in re.findall(r"^shaking (\d\.\d+): expert (\d+)%, 200 demonstrations (\d+)%", run("b07"), re.MULTILINE)}
for size_, want in (("0.002", "62%"), ("0.004", "0%")):
    cells = row("깨끗한 시연 200개", f"{size_}rad")
    ok(f"shaken by {size_}: class {want}, here {shaking.get(size_)}", cells[2] == want and cells[3] == f"{shaking.get(size_, ('', '?'))[1]}%", cells)
ok("the expert succeeds everywhere, here too", len(shaking) == 4 and all(e == "100" for e, _ in shaking.values()), shaking)
cells = row("깨끗한 시연 25개에 DAgger 5회차", "0.004rad")
deck(23, "회차: int = 5, 에피소드: int = 25, 흔들림: float = 0.004")
deck(24, "흔들림 0.004에서 100%, 흔들림 없이 100%")
final = re.search(r"^after round 5: shaken by 0\.004 (\d+)%, not shaken (\d+)%", run("b09"), re.MULTILINE)
ok("DAgger: class 100 %, here as printed", cells[2] == "100%" and final is not None and cells[3] == f"{final.group(1)}%", (cells, final and final.groups()))
cells = row("흔들며 시연 50개", "0.004rad")
deck(25, "0.0063, 성공률 흔들림 없이 100% / 0.004에서 100%", "DART, 2017")
dart = re.search(r"^50 shaken demonstrations: .*shaken by 0\.004 (\d+)%", run("b10"), re.MULTILINE)
ok("shaken demonstrations: class 100 %, here as printed", cells[2] == "100%" and dart is not None and cells[3] == f"{dart.group(1)}%", (cells, dart and dart.groups()))
deck(22, "오차 누적, 또는 공변량 이동", "본 적 없는 상태")
rounds_class = re.findall(r"25번 중 (\d+)번 성공", slide(24))
rounds_here = re.findall(r"^round \d: (\d+) of 25", run("b09"), re.MULTILINE)
ok("rounds of the class: 0, 25, 17, 25, 25", rounds_class == ["0", "25", "17", "25", "25"] and row("수업")[1:] == rounds_class, rounds_class)
ok(f"rounds here: {', '.join(rounds_here)}", len(rounds_here) == 5 and row("여기")[1:] == rounds_here, row("여기"))

# ------------------------------------------------------------------ session 18
section("session 18")
deck(30, "시연 100개(왼쪽 50, 오른쪽 50)", "기둥 한가운데", "MSE 정책 성공률: 0%")
cells = row("MSE")
ok("the mean: 0 % in the class and here", cells[1:3] == ["0%", "0%"] and "success 0%" in run("b11"), cells)
deck(33, "혼합 가우시안 100% 51% 2.6", "혼합 가우시안 덩어리 99% 41% 1.8", "확산 92% 47% 2.8", "확산 덩어리 95% 50% 1.3", "처음 25걸음, 횟수")
deck(32, "앞으로 k걸음의 행동을 한꺼번에")
fork = {name: (rate, turns) for name, rate, turns in re.findall(r"^(.+?): success (\d+)%, left \d+%, changes (\d\.\d)", run("b12"), re.MULTILINE)}
for name, start, rate, turns in (("mixture", "혼합 가우시안", "100%", "2.6"), ("mixture, chunks", "혼합 가우시안, 덩어리", "99%", "1.8"), ("diffusion", "확산", "92%", "2.8"), ("diffusion, chunks", "확산, 덩어리", "95%", "1.3")):
    cells = row(start)
    here = fork.get(name, ("?", "?"))
    ok(f"{name}: class {rate} and {turns}, here {here}", cells[1:] == [rate, f"{here[0]}%", turns, here[1]], cells)
for start in ("혼합 가우시안", "확산"):
    alone, chunked = ([float(c) for c in row(s)[3:]] for s in (start, f"{start}, 덩어리"))
    ok(f"{start}: chunks waver less in the class and here", all(b < a for a, b in zip(alone, chunked, strict=True)), (alone, chunked))
deck(35, "lerobot-record", "lerobot-train", "lerobot-rollout")
deck(36, "서보를 풀고 손으로 끈다", "0.05초마다 읽으면", "리더 팔 없이")
deck(38, "들지 못함 44, 들었지만 실패 4", "들지 못함 39, 들었지만 실패 11", "흔들며 시연 50 실패 없음", "DAgger 실패 없음", "0.006rad(처음)")
deck(42, "깨끗한 BC는 0~4%", "처음 겪는 0.006rad에서도 100%")
near("25 clean demonstrations on the shaking arm, per cent", 100 * (50 - 44 - 4) / 50, 4, 0)
near("200 clean demonstrations", 100 * (50 - 39 - 11) / 50, 0, 0)
practice = {(s, name): rate for s, name, rate in re.findall(r"^shaking (0\.00[46]), (.+?): success (\d+)%", run("b13"), re.MULTILINE)}
for name, start, small, large in (("25 clean", "깨끗한 시연 25개", "4%", "0%"), ("200 clean", "깨끗한 시연 200개", "0%", "0%"), ("50 shaken", "흔들며 시연 50개", "100%", "100%"), ("DAgger", "DAgger", "100%", "100%")):
    found = [line for line in LESSON.split("\n") if re.match(rf"\| {start} \| \d+% \|", line)]
    cells = [c.strip() for c in found[0].strip("| ").split(" | ")] if len(found) == 1 else []
    here = [f"{practice.get((s, name), '?')}%" for s in ("0.004", "0.006")]
    ok(f"{name}: class {small} and {large}, here {' and '.join(here)}", cells[1:] == [small, here[0], large, here[1]], cells)

# ------------------------------------------------------------------ words and questions
section("words and questions")
deck(23, "① 시연으로 BC를 학습")
deck(6, "관절 6개를 얼마나 더 돌릴지")
deck(31, "50단계")
deck(26, "10개, 25개로 줄여")
lab = dict(re.findall(r"^(\d+) shaken demonstrations: .*shaken by 0\.004 (\d+)%", run("lab17"), re.MULTILINE))
ok(f"the exercise of session 17 here: {lab}", set(lab) == {"10", "25"} and all(f"{rate}%" in LESSON[LESSON.index("**문제 3.**"):] for rate in lab.values()), lab)

print()
if failed:
    sys.exit(f"{len(failed)} values differ: " + "; ".join(failed))
print("OK")
