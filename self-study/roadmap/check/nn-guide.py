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
SECTIONS = {"1.7": "과적합", "3.2": "선형 회귀", "5.1": "기울기", "5.3": "선형 회귀를 손으로", "5.4": "미분 맡기기", "5.5": "계산 그래프", "5.6": "연쇄 법칙", "5.7": "zero_grad", "5.8": "기록 끄기", "5.10": "학습률", "5.11": "미니배치", "6.1": "가중치 + 편향", "6.2": "활성화 함수", "6.4": "파라미터", "6.5": "손실 함수", "6.6": "옵티마이저", "6.7": "학습 루프",
            "8.4": "배치 정규화", "9.1": "합성곱", "9.2": "패딩과 보폭", "9.3": "채널", "9.4": "풀링", "9.6": "밀어도", "9.7": "배치 정규화", "9.8": "유명한 구조", "10.1": "사전학습 모델", "10.2": "입력 전처리", "10.4": "특징 추출", "10.6": "미세조정",
            "8.1": "과적합", "8.2": "가중치 감쇠", "8.6": "초기화", "8.7": "학습률 스케줄러", "8.8": "조기 종료", "8.9": "클리핑", "8.11": "디버깅", "17.1": "메모리", "17.2": "그래디언트 누적"}
TOPICS = {121: "과적합", 124: "평균과 표준편차", 125: "테스트 데이터", 139: "eval", 171: "그래디언트 누적", 172: "4배", 134: "더합니다", 135: "경사하강법", 136: "발산", 137: "실수", 138: "nn.Linear", 140: "로짓", 141: "교차 엔트로피", 147: "초기화", 148: "클리핑", 146: "배치 정규화", 149: "출력", 150: "파라미터 수", 151: "최대 풀링", 152: "잔차 블록", 153: "특징 추출", 154: "정규화", 155: "배치 정규화"}
failed: list[str] = []


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


holds("twenty-eight rows", len(ROWS) == 28)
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
