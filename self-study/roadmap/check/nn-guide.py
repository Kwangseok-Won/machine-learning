"""The finder table of nn-guide against the textbook's list of sections and the exam questions (standard library only).

    python check/nn-guide.py      last line OK, or what does not fit
"""
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BOOK = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["book2"]["chapters"]
ROWS = [line for line in (KIT / "lessons" / "nn-guide.md").read_text(encoding="utf-8").split("\n") if line.startswith("| ") and "lesson:" in line]
QUESTIONS = "\n".join((KIT.parent / "midterm" / "content" / f"{name}.md").read_text(encoding="utf-8") for name in ("q121-150", "q151-180"))
SECTIONS = {"1.7": "과적합", "3.2": "선형 회귀", "5.1": "기울기", "5.3": "선형 회귀를 손으로", "5.10": "학습률", "6.1": "가중치 + 편향", "6.2": "활성화 함수", "6.4": "파라미터", "6.5": "손실 함수", "8.1": "과적합"}
TOPICS = {121: "과적합", 125: "테스트 데이터", 135: "경사하강법", 136: "발산", 138: "nn.Linear"}
failed: list[str] = []


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


holds("ten rows", len(ROWS) == 10)
cited = sorted(set(re.findall(r"book2:(\d+\.\d+)", "\n".join(ROWS))), key=lambda s: [int(n) for n in s.split(".")])
holds("the sections of the table are the ones checked here", set(cited) == set(SECTIONS))
for number in cited:
    title = BOOK[number.split(".")[0]]["sections"][number]
    holds(f"book {number}: {title}", SECTIONS.get(number, "?") in title)
asked = {int(n) for n in re.findall(r"midterm3#q(\d+)", "\n".join(ROWS))}
holds("the questions of the table are the ones checked here", asked == set(TOPICS))
for number in sorted(asked):
    block = QUESTIONS.split(f"## {number}번\n")[1].split("\n## ")[0]
    holds(f"question {number}: {TOPICS[number]}", TOPICS[number] in block.split("### 핵심")[1].split("### ")[0])

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
