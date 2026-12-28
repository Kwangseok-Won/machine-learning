"""The finder table of transformer-guide against the textbook's list of sections and the exam questions (standard library only).

    python check/transformer-guide.py      last line OK, or what does not fit
"""
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BOOK = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["book2"]["chapters"]
ROWS = [line for line in (KIT / "lessons" / "transformer-guide.md").read_text(encoding="utf-8").split("\n") if line.startswith("| ") and "lesson:" in line]
QUESTIONS = "\n".join((KIT.parent / "midterm" / "content" / f"{name}.md").read_text(encoding="utf-8") for name in ("q151-180",))
SECTIONS = {"10.1": "사전학습 모델", "12.1": "어텐션", "12.2": "제곱근", "12.3": "셀프 어텐션", "12.4": "마스크", "12.5": "멀티헤드", "12.6": "위치 정보", "12.7": "트랜스포머 블록", "12.8": "작은 GPT", "12.9": "들여다보기",
            "13.3": "토큰화", "13.5": "서브워드", "13.6": "토크나이저", "13.7": "임베딩", "14.1": "언어 모델", "14.2": "다음 토큰", "14.3": "디코딩", "14.6": "메모리"}
TOPICS = {159: "제곱근", 160: "마스크", 161: "위치", 162: "12C", 163: "서브워드", 164: "attention_mask"}
failed: list[str] = []


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


holds("twenty-five rows", len(ROWS) == 25)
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
for number, word in ((165, "LoRA"), (166, "LoRA")):        # the line under the table
    holds(f"question {number}: {word}", word in QUESTIONS.split(f"## {number}번\n")[1].split("### 풀이")[0])
holds("book 14.7: LoRA", "LoRA" in BOOK["14"]["sections"]["14.7"])

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
