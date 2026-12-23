"""What the part ch17-sessions says, held against the deck, against our own runs and against a second calculation
(standard library only).

    python check/ch17-sessions.py            prints what was compared; last line OK, or what differs

Three kinds of numbers stand in the part: "class" from the deck learn3c (looked up here on the page that
check/ch17-sessions.md names), "here" from the outputs of the English class code, and numbers that follow from others
(computed here in another way than in the class code).
"""
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASS = HERE.parent.parent / "robotics" / "en" / "17-reinforcement-learning"
DECK = json.loads((HERE.parent.parent / "decks" / "data" / "learn3c.json").read_text(encoding="utf-8"))["pages"]
LESSON = (HERE.parent / "lessons" / "ch17-sessions.md").read_text(encoding="utf-8")
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    ok(f"{what}: {value:.6g} (written {want:g})", abs(value - want) <= tolerance, value)


def deck(page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", DECK[page - 1]["text"])
    missing = [w for w in words if w not in text]
    ok(f"deck page {page}: {', '.join(words)[:110]}", not missing, missing)


def out(name: str) -> str:
    return (CLASS / "outputs" / f"{name}.txt").read_text(encoding="utf-8")


def numbers(text: str) -> list[float]:
    return [float(x) for x in re.findall(r"(?<![\w.])[+-]?\d+(?:\.\d+)?", text)]


def row(start: str) -> list[str]:
    """The cells of the one table row of the lesson that starts so."""
    found = [line for line in LESSON.split("\n") if line.startswith(f"| {start} |")]
    ok(f"one table row starts with {start}", len(found) == 1, len(found))
    return [cell.strip() for cell in found[0].strip("| ").split(" | ")] if found else [""] * 9


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ the finder
section("찾아가기")
PLACES = {(10, 14): "reset과 step", (15, 18): "정책", (21, 24): "할인", (25, 28): "가치", (19, 20): "terminated", (69, 71): "truncated", (36, 40): "Q-러닝", (41, 43): "표의 한계",
          (44, 48): "정책 경사", (49, 52): "분산", (60, 62): "행위자-비평가", (63, 72): "GAE", (73, 77): "클리핑", (78, 81): "학습 고리", (88, 92): "환경 만들기", (93, 97): "보상 크기",
          (98, 101): "보상 해킹", (102, 108): "행동 범위", (115, 118): "seed", (119, 121): "표본 효율", (122, 125): "저장", (126, 129): "PPO 대 MPPI"}
for (first, last), word in PLACES.items():
    ok(f"the finder names {first} to {last}", f"(deck:learn3c#{first})~" in LESSON and f"(deck:learn3c#{last})" in LESSON)
    if last not in (71,):
        deck(last, word, "cheat sheet")
    before = DECK[first - 2]["text"].split("\n")[0]
    ok(f"page {first - 1} belongs to what comes before", word not in before or first in (69, 126), before)
for page in (31, 55, 84, 111, 132):
    deck(page, "확인 Q.")
deck(139, "용어 사전 (1/2)")
deck(140, "용어 사전 (2/2)")

# ------------------------------------------------------------------ session 11
section("11차시")
returns = {}
for gamma in (0.9, 0.99, 0.999):
    g = 0.0
    for _ in range(1000):
        g = 1 + gamma * g
    returns[gamma] = g
for line, gamma in zip(out("b05_discount").split("\n"), returns, strict=False):
    near(f"sum of 1000 ones with gamma {gamma}, the closed form", (1 - gamma ** 1000) / (1 - gamma), returns[gamma], 1e-9)
    ok("and in the output of b05", f"{returns[gamma]:.2f}" in line, line)
near("10 after 50 steps with 0.99", 10 * 0.99 ** 50, 6.05, 0.005)
near("10 after 50 steps with 0.9", 10 * 0.9 ** 50, 0.05, 0.005)
steps = [int(n) for n in re.findall(r"episode \d: +(\d+) steps", out("b02_random_policy"))]
ok("random pushes: 5, 3, 4, 12, 5 steps", steps == [5, 3, 4, 12, 5] and "| 5, 3, 4, 12, 5 |" in LESSON, steps)
ends = re.findall(r"ended at step (\d+), terminated=(\w+), truncated=(\w+)", out("b03_hand_policy"))
ok("hand-written policies: falls at 289, cut at 1000", ends == [("289", "True", "False"), ("1000", "False", "True")], ends)
ok("value of the first state: 4.35 and 100.00", "4.35" in out("b06_value_estimate") and "100.00" in out("b06_value_estimate"))
near("a pole that stands for 1000 steps is worth", (1 - 0.99 ** 1000) / 0.01, 100.00, 0.005)

# ------------------------------------------------------------------ session 12
section("12차시")
ROOM = ["......", "......", "......", "S####C"]
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def go(cell: tuple[int, int], move: tuple[int, int]) -> tuple[tuple[int, int], float]:
    r, c = min(max(cell[0] + move[0], 0), 3), min(max(cell[1] + move[1], 0), 5)
    return ((3, 0), -100.0) if ROOM[r][c] == "#" else ((r, c), -1.0)


values = {(r, c): 0.0 for r in range(4) for c in range(6)}
for _ in range(200):                                              # value iteration, no episode and no luck
    values = {cell: 0.0 if ROOM[cell[0]][cell[1]] == "C" else max(reward + 0.99 * values[to] for to, reward in (go(cell, m) for m in MOVES)) for cell in values}
near("the best value of the start cell", values[(3, 0)], -6.8, 0.05)
near("which is seven steps of -1", -(1 - 0.99 ** 7) / 0.01, values[(3, 0)], 1e-9)
ok("Q-learning found a way of seven steps with that score", "takes 7 steps" in out("b07_qlearning") and "-6.8" in out("b07_qlearning"))
ok("ten parts for each of 4 numbers: 10,000 cells; for 348: 10^348", 10 ** 4 == 10000 and "10^348" in out("b08_table_size"))
deck(41, "348")
rng = random.Random(1)
for name, shift, base, want, wrong in (("rewards as they are", 0.0, False, 1.88, 1.8), ("+100", 100.0, False, 49.10, 48.0), ("+100 minus the mean", 100.0, True, 1.10, 0.0)):
    estimates = []
    for _ in range(4000):
        a = [rng.gauss(0, 0.5) for _ in range(16)]
        r = [shift - (x - 1.5) ** 2 for x in a]
        m = sum(r) / 16 if base else 0.0
        estimates.append(sum(x / 0.25 * (y - m) for x, y in zip(a, r, strict=True)) / 16)
    mean = sum(estimates) / len(estimates)
    spread = math.sqrt(sum((e - mean) ** 2 for e in estimates) / len(estimates))
    near(f"{name}: spread of the direction, drawn again here", spread, want, 0.06 * want)
    near(f"{name}: share that points the wrong way, per cent", 100 * sum(e < 0 for e in estimates) / len(estimates), wrong, 2.5)
for name, cells in (("기준선 없음", row("기준선 없음")), ("기준선 있음", row("기준선 있음"))):
    ok(f"b12, {name}: here {cells[2]}", cells[2] in out("b12_reinforce_ip"), cells)
deck(51, "400", "269", "257", "818", "482", "577")

# ------------------------------------------------------------------ session 13
section("13차시")
source = (CLASS / "b14_gae_check.py").read_text(encoding="utf-8")
reward, value, following = ([float(x) for x in re.search(rf"^{name} = torch\.tensor\(\[(.+?)\]\)", source, re.MULTILINE).group(1).split(",")] for name in ("reward", "value", "next_value"))
printed = [numbers(line.split(":")[1]) for line in out("b14_gae_check").strip().split("\n")]
surprise = [r + 0.9 * n - v for r, n, v in zip(reward, following, value, strict=True)]
for lam, line in ((0.0, 0), (1.0, 2), (0.95, 4)):
    forward = [sum((0.9 * lam) ** (k - t) * surprise[k] for k in range(t, 4)) for t in range(4)]     # the sum written out, forwards
    ok(f"GAE with lambda {lam}: {[round(x, 3) for x in forward]}", all(abs(a - b) < 0.00051 for a, b in zip(forward, printed[line], strict=True)), printed[line])
ok("the first two lines are the same, and the next two", printed[0] == printed[1] and printed[2] == printed[3])
clip = {(a, r): min(r * a, min(max(r, 0.8), 1.2) * a) for a in (1, -1) for r in (0.5, 1.0, 1.5, 2.0)}
ok("clipping: +1 stops at 1.2, -1 is not spared", [clip[1, r] for r in (0.5, 1.0, 1.5, 2.0)] == [0.5, 1.0, 1.2, 1.2] and [clip[-1, r] for r in (0.5, 1.0, 1.5, 2.0)] == [-0.8, -1.0, -1.5, -2.0], clip)
ok("and so in the output of b15", all(f"{r}->{v:+.2f}" in out("b15_clip_plot") for (_, r), v in clip.items()))
near("updates from 2048 steps", 2048 / 64 * 10, 320, 0)
cells = row("500을 처음 넘은 걸음")
ok("b16 here", re.findall(r"at step (\d+)", out("b16_ppo_ip")) == cells[2].split(", "), cells)
ok("these steps are whole rounds of 2048", all(int(n) % 2048 == 0 for n in (cells[1] + ", " + cells[2]).split(", ")))
deck(76, "32768~40960", "10판 모두 1000")                      # the three numbers themselves: the book, chapter 17, output of b16
ok("all 30 test episodes last 1000 steps", out("b16_ppo_ip").count("1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000") == 3)

# ------------------------------------------------------------------ session 14
section("14차시")
ok("b18: still -5870, random -5623", "-5870" in out("b18_env_check") and "-5623" in out("b18_env_check"))
near("the policy's share of the cut gradient, reward as it is", 0.5 * 0.131 / math.hypot(0.131, 409.1), 0.00016, 5e-6)
near("and with 0.1", 0.5 * 0.131 / math.hypot(0.131, 40.9), 0.00160, 5e-6)
rates = [re.findall(r"(\d+)%", out(name)) for name in ("b21_scaled", "b23_observation")]
ok("success rates here: 0, 100 and 0, 100, 100 %", rates == [["0", "100"], ["0", "100", "100"]], rates)
ok("the table says so", [row(name)[2] for name in ("보상을 그대로 줌", "보상에 0.1을 곱함", "각도를 그대로 보여 줌", "cos과 sin으로 보여 줌", "cos, sin에 정규화(normalization)를 더함")] == ["0%", "100%", "0%", "100%", "100%"])
deck(95, "0%", "100%")
deck(104, "0%", "100%", "seed 하나로 낸 결론")
turns = re.findall(r"in 6 s +(\d+\.\d) turns", out("b22_reward_hack"))
ok("the bonus for speed: 10.9 turns here", turns == ["0.5", "10.9"], turns)
deck(99, "10.8바퀴")
near("spread of a fresh policy in a range of -1 to 1, per cent", 100 * 0.611 / 2, 31, 0.5)
near("in a range of -2000 to 2000", 100 * 0.611 / 4000, 0.02, 0.005)
ok("exp(-0.5) is the first spread", abs(math.exp(-0.5) - 0.61) < 0.005)

# ------------------------------------------------------------------ session 15
section("15차시")
CLASS_RATES, CLASS_SUMS = [100, 0, 0, 30, 100], [-1780, -1835, -4525, -2878, -2223]
deck(116, "−1780 −1835 −4525 −2878 −2223", "100% 0% 0% 30% 100%")  # noqa: RUF001
runs = re.findall(r"seed (\d): last mean reward sum +(-\d+), success rate over 20 test episodes +(\d+)%", out("b25_seeds"))
ok("five seeds here", len(runs) == 5, runs)
for (seed, total, rate), class_rate, class_sum in zip(runs, CLASS_RATES, CLASS_SUMS, strict=False):
    want = [seed, f"{class_rate}%", f"{rate}%", f"−{-class_sum}", f"−{total.lstrip('-')}"]                       # noqa: RUF001
    ok(f"row of seed {seed}: {want}", want == row(seed), row(seed))
near("mean of the class's five", sum(CLASS_RATES) / 5, 46, 0)
near("mean of the five here", sum(int(r) for *_, r in runs) / 5, 46, 0)
nudged = (HERE.parent / "code" / "ch17-sessions" / "tiny_difference.txt").read_text(encoding="utf-8")
drift, after = re.findall(r"models (\d\.\d+)", nudged), re.findall(r"episodes (\d+)%", nudged)
ok("one number changed by 1e-7: 100, 0, 0, 65, 30 %", ", ".join(f"{r}%" for r in after) in LESSON, after)
ok("the result of three seeds changes", sum(a != r for a, (_, _, r) in zip(after, runs, strict=False)) == 3)
ok("after 2 rounds as before, after 5 more than 3000 times as much, after 10 over 0.2", drift[0] == drift[1] and 3000 < float(drift[2]) / 1e-7 < 4000 and float(drift[3]) > 0.2, drift)
near("200,000 steps in minutes", 200_000 * 0.01 / 60, 33, 0.5)
near("steps that MPPI rolls out in one episode", 600 * 128 * 100, 7_680_000, 0)
deck(126, "7,680,000", "3.35", "3.65", "0.015ms", "1.975ms")
deck(123, "44초")
here = re.findall(r"(PPO|MPPI) +100% +(\d\.\d\d) s \(.+?\) +(\d+\.\d+) ms", out("b27_compare"))
ok("b27 here: 3.36 and 3.65 s, PPO chooses over a hundred times faster", [t for _, t, _ in here] == ["3.36", "3.65"] and float(here[1][2]) > 100 * float(here[0][2]), here)
deck(128, "모델만 고치면 된다")

print()
if failed:
    sys.exit(f"{len(failed)} values differ: " + "; ".join(failed))
print("OK")
