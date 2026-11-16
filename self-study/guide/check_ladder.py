"""check_ladder.py - private: asserts the rules for ladder.json and prints a short report.

Expected values (stage ids, seen list, prep links, level counts) are written out
here again on purpose, so this check does not just read back make_ladder.py.

    python -I -B -X utf8 check_ladder.py            # all checks, short summary
    python -I -B -X utf8 check_ladder.py --edges    # also print the answer for every edge input
"""
import copy
import importlib.util
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON_URL = "https://school.programmers.co.kr/learn/courses/30/lessons/%d"
ORDER_PAGE = "https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f"

EXPECTED_IDS = [
    [120812, 120853, 120861, 120866],
    [12906, 1845, 42576, 42748, 86491, 42840, 42862],
    [12939, 12951, 70129, 12924, 12911, 12941],
    [138476, 42577, 42578],
    [12915, 42746, 42747],
    [12909, 12973, 76502, 154539, 42584],
    [159994, 42586, 42587, 42583],
    [1844, 154540, 159993, 154538, 169199, 43165],
    [42842, 42839, 87946, 84512, 86971],
    [42626, 42885, 42883, 42860],
    [12945, 12914, 12900, 12913],
]
SEEN_LIST = [1844, 1845, 12906, 12909, 12914, 12951, 42576, 42577, 42583, 42584, 42586, 42587, 42748,
             42839, 42840, 42842, 42885, 43165, 86491, 87946, 120812, 138476, 154540,
             42884, 42895, 42898, 43105, 43162]
EXPECTED_PREP = {
    0: [("코딩테스트 입문 (Lv.0)", "https://school.programmers.co.kr/learn/challenges/beginner"),
        ("코딩 기초 트레이닝 (Lv.0)", "https://school.programmers.co.kr/learn/challenges/training"),
        ("과정 교재 파이썬 입문 7장 반복문", "https://pilab-textbook.fly.dev/#/python/ch07_loop"),
        ("과정 교재 파이썬 입문 5장 가변객체", "https://pilab-textbook.fly.dev/#/python/ch05_mutable")],
    1: [("프로그래머스 Lv.1 목록 (정답률순)",
         "https://school.programmers.co.kr/learn/challenges?order=acceptance_desc&levels=1&languages=python3")],
    3: [("연습 탭의 줄 세우기: 개수 세기", "#drill-parsons")],
    5: [("연습 탭의 줄 세우기: 괄호 검사", "#drill-parsons")],
    7: [("연습 페이지 '꺼내는 순서' (2번, 3번 구간)", ORDER_PAGE),
        ("과정 교재 로봇 제어 15장 경로 계획 실습", "https://pilab-textbook.fly.dev/#/robotics/ch15_planning_lab"),
        ("과정 실습 rb-lab11-astar", "https://pilab-textbook.fly.dev/#/robotics/lab/rb-lab11-astar")],
    10: [("연습 페이지 '꺼내는 순서' (6번 구간)", ORDER_PAGE)],
}
LEVEL_COUNTS = {0: 4, 1: 9, 2: 38}
SEEN_COUNTS = (23, 5)
FORBIDDEN = ["def ", "!", "—", "–", "아니라"]   # code, exclamation, em/en dash, "A가 아니라 B"
CODE_CHARS = set("()[]{}=+*/<>%_`")                      # hint 1 carries no code and no formula


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or 0xFE00 <= o <= 0xFE0F


def level_of(row):
    return int(row[3].split()[-1])


def main(argv):
    with open(os.path.join(HERE, "ladder.json"), encoding="utf-8") as f:
        ladder = json.load(f)
    verify, solutions, maker = load("verify"), load("solutions"), load("make_ladder")
    with open(maker.KIT_JSON, encoding="utf-8") as f:
        kit = json.load(f)
    kit_by_id = {int(row[1]): row for row in kit}
    problems = []

    def check(ok, message):
        if not ok:
            problems.append(message)

    # stages, prep links
    stages = ladder["stages"]
    check([s["n"] for s in stages] == list(range(11)), "stage numbers are not 0..10 in order")
    for s, ids in zip(stages, EXPECTED_IDS):
        check([it["id"] for it in s["items"]] == ids, "stage %d: ids differ from the task" % s["n"])
        check(all(isinstance(s[k], str) and s[k].strip() for k in ("title", "goal", "exit")),
              "stage %d: empty title/goal/exit" % s["n"])
        got_prep = [(p["label"], p["url"]) for p in s["prep"]]
        check(got_prep == EXPECTED_PREP.get(s["n"], []), "stage %d: prep links differ" % s["n"])

    # hinted items
    items = [it for s in stages for it in s["items"]]
    ids = [it["id"] for it in items]
    check(len(items) == 51, "hinted items: %d, want 51" % len(items))
    check(len(set(ids)) == len(ids), "duplicate ids among hinted items")
    results = {r["id"]: r for r in verify.run_all(solutions)}
    hint_lengths = []
    for it in items:
        lid = it["id"]
        r = results.get(lid)
        check(r is not None and not r["errors"] and r["rows"] > 0 and r["passed"] == r["rows"],
              "%d: no passing solution (%s)" % (lid, r and r["errors"][:1]))
        page = verify.parse_page(lid)
        check(it["title"] == page["title"], "%d: title differs from the page" % lid)
        check(it["level"] == page["level"], "%d: level differs from the page" % lid)
        if lid in kit_by_id:
            row = kit_by_id[lid]
            check(row[2].strip() == page["title"] and level_of(row) == page["level"],
                  "%d: Kit list and page disagree" % lid)
        check(it["url"] == LESSON_URL % lid, "%d: url" % lid)
        check(isinstance(it["tool"], str) and 0 < len(it["tool"]) <= 10, "%d: tool tag" % lid)
        check(isinstance(it["seen"], bool), "%d: seen is not a bool" % lid)
        hints = it["hints"]
        if not (isinstance(hints, list) and len(hints) == 3):
            check(False, "%d: needs exactly three hints" % lid)
            continue
        for n, h in enumerate(hints, 1):
            hint_lengths.append(len(h))
            check(isinstance(h, str) and 20 <= len(h) <= 150, "%d hint %d: %d chars" % (lid, n, len(h)))
            check("\n" not in h and "\r" not in h, "%d hint %d: line break" % (lid, n))
            for bad in FORBIDDEN:
                check(bad not in h, "%d hint %d: contains %r" % (lid, n, bad))
            check(not any(is_emoji(ch) for ch in h), "%d hint %d: emoji" % (lid, n))
            check(h.endswith("다.") or h.endswith("요."), "%d hint %d: does not end politely" % (lid, n))
        check(not CODE_CHARS & set(hints[0]), "%d hint 1: code or formula symbols %s"
              % (lid, sorted(CODE_CHARS & set(hints[0]))))
        check(hints[2].endswith("넣어 보세요.") and hints[2].endswith(maker.edge_sentence(lid)),
              "%d hint 3: must end with its edge inputs" % lid)
        check(2 <= len(maker.EDGES.get(lid, [])) <= 3, "%d: needs two or three edge inputs" % lid)
    levels = Counter(it["level"] for it in items)
    check(dict(levels) == LEVEL_COUNTS, "level counts %s" % dict(sorted(levels.items())))

    # rest of the Kit
    rest = ladder["kit_rest"]
    rest_ids = [k["id"] for k in rest]
    expected_rest = [int(row[1]) for row in kit if level_of(row) >= 3 and int(row[1]) not in set(ids)]
    check(rest_ids == expected_rest, "kit_rest ids differ from the Kit list")
    for k in rest:
        row = kit_by_id.get(k["id"])
        check(row is not None and k["title"] == row[2].strip() and k["level"] == level_of(row) >= 3
              and k["part"] == maker.PARTS[row[0]] and k["url"] == LESSON_URL % k["id"]
              and isinstance(k["seen"], bool) and "hints" not in k, "kit_rest %d: fields" % k["id"])

    # seen flags
    for entry in items + rest:
        check(entry["seen"] == (entry["id"] in SEEN_LIST), "%d: seen flag" % entry["id"])
    seen_counts = (sum(it["seen"] for it in items), sum(k["seen"] for k in rest))
    check(seen_counts == SEEN_COUNTS, "seen counts %s, want %s" % (seen_counts, SEEN_COUNTS))
    check(not set(SEEN_LIST) - set(ids) - set(rest_ids), "seen ids missing from the ladder: %s"
          % sorted(set(SEEN_LIST) - set(ids) - set(rest_ids)))

    # every edge input runs through the answer key
    edge_runs = 0
    for lid in ids:
        func = getattr(solutions, "s%d" % lid)
        for args in maker.EDGES.get(lid, []):
            try:
                out = func(*copy.deepcopy(args))
            except Exception as exc:
                check(False, "%d: edge input %r raised %s" % (lid, args, exc))
                continue
            edge_runs += 1
            if "--edges" in argv:
                text = maker.show(args)
                print("%6d %-46s -> %r" % (lid, text if len(text) <= 46 else text[:43] + "...", out))

    rows = sum(results[i]["rows"] for i in ids if i in results)
    passed = sum(results[i]["passed"] for i in ids if i in results)
    print("stages %d | hinted items %d (unique %d) | kit_rest %d" % (len(stages), len(items), len(set(ids)), len(rest)))
    print("levels " + " ".join("Lv.%d=%d" % kv for kv in sorted(levels.items())))
    print("sample rows passed %d/%d | edge inputs run %d" % (passed, rows, edge_runs))
    print("hint length min %d max %d | seen %d stage items + %d kit_rest"
          % (min(hint_lengths), max(hint_lengths), seen_counts[0], seen_counts[1]))
    if problems:
        print("FAILED %d checks:" % len(problems))
        for p in problems:
            print("  " + p)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
