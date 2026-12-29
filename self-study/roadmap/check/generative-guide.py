"""The finder table of generative-guide against the textbook's list of sections and the exam questions (standard library only).

    python check/generative-guide.py      last line OK, or what does not fit
"""
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BOOK = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["book2"]["chapters"]
TEXT = (KIT / "lessons" / "generative-guide.md").read_text(encoding="utf-8")
ROWS = [line for line in TEXT.split("\n") if line.startswith("| ") and "lesson:" in line]
QUESTIONS = (KIT.parent / "midterm" / "content" / "q151-180.md").read_text(encoding="utf-8")
SECTIONS = {"15.1": "오토인코더", "15.2": "잠재 공간", "15.5": "새 그림을 그릴 수 있을까", "15.6": "VAE", "15.7": "GAN", "15.8": "확산 모델", "15.9": "평가", "15.10": "조건부", "19.11": "증류"}
TOPICS = {167: "재매개변수화", 168: "확산 모델"}
failed: list[str] = []


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


holds("twenty rows", len(ROWS) == 20)
holds("the sections of the text are the ones checked here", set(re.findall(r"book2:(\d+\.\d+)", TEXT)) == set(SECTIONS))
for number, words in SECTIONS.items():
    title = BOOK[number.split(".")[0]]["sections"][number]
    holds(f"book {number}: {title}", words in title)
holds("the questions of the table are the ones checked here", {int(n) for n in re.findall(r"midterm3#q(\d+)", TEXT)} == set(TOPICS))
for number, words in TOPICS.items():
    block = QUESTIONS.split(f"## {number}번\n")[1].split("\n## ")[0]
    holds(f"question {number}: {words}", words in block.split("### 핵심")[1].split("### ")[0])
# Every part of this page that has a place of its own stands in the table once.
for lesson in ("vae", "ddpm", "flow-matching", "one-step-flow"):
    parts = re.findall(rf"^### .+ {{#{lesson}-([\w-]+)}}$", (KIT / "lessons" / f"{lesson}.md").read_text(encoding="utf-8"), re.M)
    missing = [p for p in parts if p not in ("check", "more", "one-shot", "robot", "compare") and f"lesson:{lesson}#{p})" not in "\n".join(ROWS)]
    holds(f"every part of {lesson} is in the table {missing}", not missing)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
