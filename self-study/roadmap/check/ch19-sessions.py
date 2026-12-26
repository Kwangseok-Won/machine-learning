"""Check slide readings and the three browser exercises."""

import io
import json
import re
import runpy
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = json.loads(
    (ROOT.parent / "decks/data/learn4.json").read_text(encoding="utf-8")
)["pages"]


def slide(number):
    return " ".join(PAGES[number - 1]["text"].split())


def example(name):
    output = io.StringIO()
    with redirect_stdout(output):
        scope = runpy.run_path(str(ROOT / "code/ch19-sessions" / name))
    return scope, output.getvalue().splitlines()


for page, phrases in {
    45: [
        "파운데이션 모델",
        "언어 모델(LLM)",
        "비전-언어 모델(VLM)",
        "개방 어휘 검출기",
        "VLA",
    ],
    46: ["80개", "'bowl' → 있음", "'box' → 없음"],
    47: ["빨간 상자: box 위치 (0.42, 0.12)", "빨간 공: sphere 위치 (0.32, 0.12)"],
    48: ["토큰 874개"],
    49: [
        "Is there a red box on the table? No.",
        "The red box is to the right of the green box.",
    ],
    52: ["(0.424, 0.120) 오차 3.7mm", "집게 최대 8cm"],
    58: ["초록 상자는 그릇에 넣지 마 | 집기(초록 상자)"],
    59: ["집기(노란 컵) → 집기(초록 상자)"],
    60: ["8단계 이하", "폭 7cm 미만", "노란 컵까지 팔이 닿지 않음"],
    61: ["OpenVLA", "손끝 이동량 6 + 집게 1"],
    63: ["그릇 가운데에서 8.6mm"],
    64: ["집게 요 80.1도 → 내려가다 부딪힘(6.5N)", "집게 요 0.5도 → 완료"],
    65: ["그릇 가운데 거리 4.4mm"],
}.items():
    for phrase in phrases:
        assert phrase in slide(page), (page, phrase)

detection, lines = example("detections.py")
rows = detection["detections"]
for query, score, (x1, y1, x2, y2) in rows:
    recorded = f"{query} → 점수 {score}, 상자 x {x1}~{x2}, y {y1}~{y2}"
    assert any(recorded in slide(page) for page in (50, 51)), query
assert lines[0] == "(418.5, 249.5) ['a red box', 'a red cube']"
assert lines[-1] == "Distinct boxes: 3"
group = detection["group_by_box"]
assert list(group(rows, 0.30).values()) == [["a red cube"], ["a red ball"]]
assert list(group(rows, 0.65).values()) == [["a red ball"]]

plan, lines = example("check_plan.py")
check = plan["check"]
pick, place = plan["plan"]
assert lines == ["pass"]
assert check([("pick", "yellow cup"), place]) == "1: out of reach"
assert check([pick, ("pick", "green box")]) == "2: hand full"
assert check([("pick", "blue bowl")]) == "1: too wide"
assert check([pick]) == "unfinished plan"
assert check([place]) == "1: hand empty"
assert check([pick, place, pick, place]) == "3: measure again"
assert check([pick, place] * 5) == "invalid plan length or type"
plan["widths"]["red box"] = 7.0
assert check([pick, place]) == "1: too wide"

goal, lines = example("verify_goal.py")
evaluate = goal["evaluate"]
observations = re.findall(r"VLM '(Yes|No)\.', 정답 (Yes|No)", slide(65))
inside = [truth == "Yes" for _, truth in observations]
answers = [answer == "Yes" for answer, _ in observations]
assert (goal["inside"], goal["answers"]) == (inside, answers)
assert lines == ["Accuracy: 75%", "Recall: 0%", "False alarms: 0"]
assert evaluate(inside, [True, False, True, False]) == (0.75, 1, 1)
assert evaluate(inside[:2], answers[:2]) == (1, None, 0)
print("OK")
