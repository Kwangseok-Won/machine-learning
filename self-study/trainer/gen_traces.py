#!/usr/bin/env python
"""Generate execution traces for the practice page.

Every trace comes from really running the code. Each instrumented run is then
checked against the learner's own notebook cell, by recording the real call
sequence with sys.setprofile, so the page can never show a hand-simulated step
that differs from what Python does.
"""
import contextlib
import io
import json
import random
import sys
import time
from collections import Counter, deque
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

NB_DIR = Path("C:/opt/sesac/machine-learning/tmp")
OUT = Path(__file__).with_name("traces.json")


def cell(nb: str, cid: str) -> str:
    d = json.loads((NB_DIR / nb).read_text(encoding="utf-8"))
    for c in d["cells"]:
        if c.get("id") == cid:
            return "".join(c["source"])
    raise KeyError(cid)


def record_calls(func_name, argnames, thunk):
    """Run thunk and record the argument tuple of every call to func_name."""
    log = []

    def prof(frame, event, arg):
        if event == "call" and frame.f_code.co_name == func_name:
            log.append(tuple(frame.f_locals.get(a) for a in argnames))

    result, error = None, None
    sys.setprofile(prof)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                result = thunk()
            except RecursionError as e:
                error = f"{type(e).__name__}: {e}"
    finally:
        sys.setprofile(None)
    return result, log, error


def options(seed, correct, wrong):
    """correct: text. wrong: list of (text, why). Stable shuffle, no duplicates."""
    seen, opts = {correct}, [{"t": correct, "ok": True}]
    for text, why in wrong:
        if text not in seen:
            seen.add(text)
            opts.append({"t": text, "ok": False, "why": why})
    random.Random(seed).shuffle(opts)
    return opts


def has_final(n) -> bool:
    """A number read aloud in Korean ends in a consonant unless its last digit is 2 이, 4 사, 5 오, 9 구."""
    return str(n)[-1] not in "2459"


def j(n, with_final, without_final):
    """Number plus the right particle, e.g. j(3, '이', '가') -> '3이', j(2, '이', '가') -> '2가'."""
    return f"{n}{with_final if has_final(n) else without_final}"


def j_ro(n):
    """Number plus 으로/로: 로 after a vowel or ㄹ (1 일, 7 칠, 8 팔), 으로 after other finals (0 영, 3 삼, 6 육)."""
    return f"{n}{'로' if str(n)[-1] in '1782459' else '으로'}"


# ---------------------------------------------------------------- 1. target
TARGET_CODE = """def solution(numbers, target):
    answer = 0

    def dfs(index, total):
        nonlocal answer
        if index == len(numbers):
            if total == target:
                answer += 1
            return

        dfs(index + 1, total + numbers[index])
        dfs(index + 1, total - numbers[index])

    dfs(0, 0)
    return answer"""


def st_target(numbers, target):
    nodes, steps, stack, done = [], [], [], []
    answer = 0
    order = []

    def lab(n):
        return f"dfs({n['i']}, {n['t']})"

    def snap(kind, line, msg, ask=None):
        steps.append({
            "k": kind, "line": line, "msg": msg, "ask": ask,
            "stack": list(stack), "done": list(done), "seen": len(nodes),
            "answer": answer,
        })

    def dfs(i, t, parent, sign):
        nonlocal answer
        nid = len(nodes)
        n = {"i": i, "t": t, "p": parent, "s": sign}
        nodes.append(n)
        order.append((i, t))
        ask = None
        if parent is not None:
            p = nodes[parent]
            other = p["t"] - numbers[p["i"]] if sign == "+" else p["t"] + numbers[p["i"]]
            first_path = sign == "+" and all(x["s"] != "-" for x in nodes)
            if sign == "-" or (first_path and i <= 2):
                wrong = [
                    (f"dfs({i}, {other})",
                     "11번 줄이 12번 줄보다 먼저입니다. 먼저 더하고, 그 가지가 끝나야 뺍니다." if sign == "+"
                     else "더하는 가지는 이미 끝났습니다. 지금은 12번 줄, 빼는 쪽입니다."),
                    (f"dfs({i - 1}, {t})", "호출할 때 index + 1을 넘깁니다. index가 그대로면 같은 숫자를 또 쓰게 됩니다."),
                    (f"dfs({i}, {p['t']})", "total도 함께 바뀝니다. numbers[index]를 더하거나 뺀 값을 넘깁니다."),
                ]
                ask = {
                    "q": f"지금 {lab(p)} 안의 {11 if sign == '+' else 12}번 줄입니다. 새로 열리는 호출은?",
                    "o": options(f"t{nid}", f"dfs({i}, {t})", wrong),
                }
        stack.append(nid)
        line = 14 if parent is None else (11 if sign == "+" else 12)
        snap("call", line, f"{lab(n)} 호출. 스택에 {len(stack)}칸이 쌓였습니다.", ask)
        if i == len(numbers):
            if t == target:
                answer += 1
                snap("hit", 8, f"index가 끝에 닿았습니다. total {j(t, '이', '가')} target {j(target, '과', '와')} 같아 answer가 {j(answer, '이', '가')} 됩니다.")
            else:
                snap("miss", 7, f"index가 끝에 닿았습니다. total {j(t, '은', '는')} target {j(target, '이', '가')} 아닙니다.")
            stack.pop()
            done.append(nid)
            return
        dfs(i + 1, t + numbers[i], nid, "+")
        child = nodes[nid + 1]
        ask = {
            "q": f"{lab(child)} 호출이 끝났습니다. 다음에 실행되는 곳은?",
            "o": options(f"r{nid}", f"{lab(n)}의 12번 줄로 돌아가 빼는 가지를 부른다", [
                (f"{lab(n)}의 11번 줄을 처음부터 다시 실행한다",
                 "돌아오면 처음부터 다시 하지 않습니다. 멈췄던 줄의 바로 다음 줄부터 이어갑니다."),
                ("dfs(0, 0)으로 바로 돌아간다", "돌아가는 곳은 자기를 부른 호출 하나뿐입니다. 스택에서 한 칸만 내려갑니다."),
                ("프로그램이 끝난다", "스택에 아직 호출이 남아 있습니다. 끝나지 않은 일이 남았습니다."),
            ]),
        }
        snap("resume", 12, f"{lab(child)} 호출이 닫혔습니다. {lab(n)} 호출은 멈췄던 11번 줄의 다음 줄인 12번 줄로 이어갑니다.", ask)
        last = len(nodes)
        dfs(i + 1, t - numbers[i], nid, "-")
        child2 = next(x for x in nodes[last:] if x["p"] == nid)
        stack.pop()
        done.append(nid)
        if parent is not None:
            p = nodes[parent]
            ask = {
                "q": f"{lab(child2)} 호출까지 끝났습니다. {lab(n)} 호출은 이제 어떻게 됩니까?",
                "o": options(f"f{nid}", f"할 일이 없으니 닫히고 {lab(p)} 호출로 돌아간다", [
                    (f"11번 줄부터 다시 실행한다", "11번 줄과 12번 줄을 모두 마쳤습니다. 다시 실행하지 않습니다."),
                    (f"12번 줄을 한 번 더 실행한다", "한 호출에서 12번 줄은 한 번만 실행됩니다."),
                ]),
            }
            snap("close", 12, f"{lab(n)} 호출은 두 줄을 모두 마쳐 닫혔습니다. {lab(p)} 호출로 돌아갑니다.", ask)
        else:
            snap("close", 15, f"{lab(n)}까지 닫혀 스택이 비었습니다. answer는 {answer}입니다.")

    dfs(0, 0, None, None)

    # cross-check against the learner's own notebook cell
    src = cell("2026-11-04.ipynb", "de974b56").split("print(solution(")[0]
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(src, ns)
    real, log, err = record_calls("dfs", ["index", "total"], lambda: ns["solution"](numbers, target))
    assert err is None and real == answer, (real, answer, err)
    assert log == order, "target trace differs from the real run"
    seen = Counter((n["i"], n["t"]) for n in nodes)
    for n in nodes:
        n["dup"] = seen[(n["i"], n["t"])] > 1
    return {
        "code": TARGET_CODE, "input": f"solution({numbers}, {target})", "nodes": nodes, "steps": steps,
        "calls": len(nodes), "distinct": len(seen), "result": answer,
    }


# ---------------------------------------------------------------- 2. pop order
POP_CODE = """from collections import deque

dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]  # 아래, 위, 오른쪽, 왼쪽
dist = {start: 0}
frontier = deque([start])
while frontier:
    now = frontier.{POP}()
    for dr, dc in dirs:
        nxt = (now[0] + dr, now[1] + dc)
        if 갈_수_있다(nxt) and nxt not in dist:
            dist[nxt] = dist[now] + 1
            frontier.append(nxt)"""

POP_GRID = [
    "S....",
    ".###.",
    ".G##.",
    ".#...",
    "...##",
]
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def find(grid, ch):
    return next((r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == ch)


def is_free(grid, p):
    r, c = p
    return 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#"


def st_pop(grid, which):
    start = find(grid, "S")
    frontier = deque([start])
    dist = {start: 0}
    steps = []

    def distlist():
        return [[r, c, d] for (r, c), d in dist.items()]

    steps.append({"k": "init", "line": 5, "msg": "출발 칸을 넣고 시작합니다. 거리는 0입니다.",
                  "now": None, "frontier": [list(x) for x in frontier], "dist": distlist(), "pushed": [], "popped": 0})
    popped = 0
    while frontier:
        before = [list(x) for x in frontier]
        now = frontier.popleft() if which == "popleft" else frontier.pop()
        popped += 1
        ask = None
        if len(before) > 1:
            end = "맨 앞을" if which == "popleft" else "맨 뒤를"
            ga, neun = ("가", "는") if which == "popleft" else ("이", "은")   # 팝레프트 / 팝
            ask = {"q": f"{which}(){ga} 꺼낼 칸을 지도에서 고르세요.", "cell": list(now), "choices": before,
                   "hint": f"{which}(){neun} 줄의 {end} 꺼냅니다."}
        steps.append({"k": "pop", "line": 7, "msg": f"{now} 꺼냄. 이 칸까지의 거리는 {dist[now]}입니다.", "ask": ask,
                      "now": list(now), "frontier": [list(x) for x in frontier], "dist": distlist(), "pushed": [],
                      "popped": popped})
        pushed = []
        for dr, dc in DIRS:
            nxt = (now[0] + dr, now[1] + dc)
            if is_free(grid, nxt) and nxt not in dist:
                dist[nxt] = dist[now] + 1
                frontier.append(nxt)
                pushed.append(list(nxt))
        msg = (f"이웃 {len(pushed)}칸을 넣고 dist[now] + 1 = {j(dist[now] + 1, '을', '를')} 적습니다." if pushed
               else "새로 넣을 이웃이 없습니다.")
        steps.append({"k": "push", "line": 11 if pushed else 8, "msg": msg, "now": list(now),
                      "frontier": [list(x) for x in frontier], "dist": distlist(), "pushed": pushed, "popped": popped})
    goal = find(grid, "G")
    steps.append({"k": "end", "line": 6, "msg": f"줄이 비었습니다. 도착 칸에 적힌 수는 {dist[goal]}입니다.", "now": None,
                  "frontier": [], "dist": distlist(), "pushed": [], "popped": popped})
    return {"steps": steps, "final": distlist(), "goal": dist[goal]}


def true_shortest(grid):
    start = find(grid, "S")
    q = deque([start])
    d = {start: 0}
    while q:
        x = q.popleft()
        for dr, dc in DIRS:
            n = (x[0] + dr, x[1] + dc)
            if is_free(grid, n) and n not in d:
                d[n] = d[x] + 1
                q.append(n)
    return d


# ---------------------------------------------------------------- 3. islands
ISLAND_CODE = """def solution(grid):
    rows, cols, = len(grid), len(grid[0])
    visited = [[False] * cols for _ in range(rows)]

    def dfs(r, c):
        visited[r][c] = True
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if grid[nr][nc] == 1 and not visited[nr][nc]:
                    dfs(nr, nc)

    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and not visited[r][c]:
                dfs(r, c) # 새 섬 발견
                count += 1
    return count"""

ISLAND_GRID = [
    [1, 1, 0, 0, 1],
    [0, 1, 0, 1, 1],
    [0, 0, 0, 0, 0],
    [1, 1, 0, 1, 0],
    [1, 0, 0, 1, 1],
]


def st_island(grid):
    rows, cols = len(grid), len(grid[0])
    visited = [[False] * cols for _ in range(rows)]
    steps, stack, order = [], [], []
    count = 0
    owner = {}

    def snap(kind, line, msg, ask=None, scan=None):
        steps.append({"k": kind, "line": line, "msg": msg, "ask": ask, "stack": [list(x) for x in stack],
                      "seen": [[r, c, owner[(r, c)]] for (r, c) in owner], "count": count, "scan": scan})

    def dfs(r, c, island, ask):
        order.append((r, c))
        visited[r][c] = True
        owner[(r, c)] = island
        stack.append((r, c))
        snap("enter", 6, f"dfs({r}, {c}) 안으로 들어왔습니다. 스택에 {len(stack)}칸입니다.", ask)
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if grid[nr][nc] == 1 and not visited[nr][nc]:
                    hint = "방향 순서는 아래, 위, 오른쪽, 왼쪽입니다. 그중 처음 만나는 안 가 본 땅으로 바로 들어갑니다."
                    dfs(nr, nc, island, {"q": f"dfs({r}, {c})에서 다음에 들어갈 칸을 지도에서 고르세요.",
                                         "cell": [nr, nc], "hint": hint})
                    snap("back", 7, f"dfs({nr}, {nc}) 호출이 끝나 dfs({r}, {c}) 호출로 돌아왔습니다. 남은 방향을 마저 살핍니다.")
        stack.pop()

    n_found = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and not visited[r][c]:
                island = n_found
                ask = None
                if n_found > 0:
                    ask = {"q": "바깥 반복문은 왼쪽 위부터 오른쪽으로 훑습니다. 다음에 dfs를 시작할 칸을 고르세요.",
                           "cell": [r, c], "hint": "아직 칠해지지 않은 땅 중 가장 먼저 만나는 칸입니다."}
                snap("scan", 16, f"바깥 반복문이 ({r}, {c})에 닿았습니다. 땅이고 아직 가지 않았습니다.", ask, [r, c])
                dfs(r, c, island, None)
                before = count
                ask = None
                if n_found < 2:
                    size = sum(1 for v in owner.values() if v == island)
                    ask = {"q": f"dfs({r}, {c}) 호출이 끝났습니다. 칸 {size}개를 돌았습니다. count는 이제 몇입니까?",
                           "o": options(f"i{r}{c}", str(before + 1), [
                               (str(before + size), "count는 칸 수를 세지 않습니다. dfs가 끝날 때마다 한 번, 섬 하나당 1씩 올라갑니다."),
                               (str(before), "17번 줄이 끝나면 18번 줄이 실행됩니다."),
                           ])}
                count += 1
                n_found += 1
                snap("count", 18, f"섬 하나를 다 돌았습니다. count가 {j(count, '이', '가')} 됩니다.", ask, [r, c])
    snap("end", 19, f"모든 칸을 훑었습니다. 섬은 {count}개입니다.")

    src = cell("2026-11-04.ipynb", "1fb7c179")
    ns = {}
    exec(src, ns)
    real, log, err = record_calls("dfs", ["r", "c"], lambda: ns["solution"](grid))
    assert err is None and real == count, (real, count, err)
    assert log == order, "island trace differs from the real run"
    return {"code": ISLAND_CODE, "grid": grid, "steps": steps, "result": count}


# ---------------------------------------------------------------- 4. parens
PAREN_CODE = """def generate_parentheses(n):
    result = []

    def dfs(left, right, s):
        if left == n and right == n:
            result.append(s)
            return

        if left < n:
            dfs(left + 1, right, s + "(")

        if right < left:
            dfs(left, right + 1, s + ")")

    dfs(0, 0, "")

    return result"""


def st_paren(n):
    nodes, steps, stack, order, result = [], [], [], [], []

    def snap(kind, line, msg, ask=None):
        steps.append({"k": kind, "line": line, "msg": msg, "ask": ask, "stack": list(stack),
                      "seen": len(nodes), "result": list(result)})

    def dfs(left, right, s, parent):
        nid = len(nodes)
        nodes.append({"s": s, "l": left, "r": right, "p": parent})
        order.append((left, right, s))
        stack.append(nid)
        can_open, can_close = left < n, right < left
        shown = s if s else "빈 문자열"
        correct = ("없음: 이미 완성" if not can_open and not can_close else
                   "( 와 ) 둘 다" if can_open and can_close else "( 만" if can_open else ") 만")
        why = {
            "( 만": f"left {left} < {j(n, '이면', '면')} ( 를 붙일 수 있습니다." + (f" right {right} < left {j(left, '이', '가')} 아니라서 ) 는 못 붙입니다." if not can_close else ""),
            ") 만": f"left가 이미 {left}입니다. n과 같으니 ( 는 더 못 붙입니다.",
            "( 와 ) 둘 다": f"left {left} < {j(n, '이고', '고')} right {right} < left {left}입니다. 두 조건이 모두 참입니다.",
            "없음: 이미 완성": f"left와 right가 모두 {n}입니다. 결과에 넣고 돌아갑니다.",
        }
        ask = {
            "q": f"s = {shown}, left {left}, right {right}. 이 자리에서 뻗을 수 있는 가지는?",
            "o": [{"t": t, "ok": t == correct, "why": why[correct]} for t in ["( 만", ") 만", "( 와 ) 둘 다", "없음: 이미 완성"]],
        }
        if left == n and right == n:
            result.append(s)
            snap("done", 6, f"{s} 완성. result에 넣습니다.", ask)
            stack.pop()
            return
        snap("node", 9, f"s = {shown}. left {left}, right {right}입니다.", ask)
        if can_open:
            dfs(left + 1, right, s + "(", nid)
            snap("back", 12, f"{shown} 자리로 돌아왔습니다. 12번 줄을 확인합니다.")
        if can_close:
            dfs(left, right + 1, s + ")", nid)
            snap("back", 14, f"{shown} 자리로 돌아왔습니다. 이 호출도 끝납니다.")
        stack.pop()

    dfs(0, 0, "", None)
    snap("end", 16, f"결과 {len(result)}개를 얻었습니다.")

    src = cell("2026-09-14.ipynb", "272c3d8b3918e55d").split("print(generate_parentheses")[0]
    ns = {}
    exec(src, ns)
    real, log, err = record_calls("dfs", ["left", "right", "s"], lambda: ns["generate_parentheses"](n))
    assert err is None and real == result, (real, result, err)
    assert log == order, "parentheses trace differs from the real run"

    # the same search with no conditions, keeping only valid strings at the end
    brute_calls = 0

    def brute(s):
        nonlocal brute_calls
        brute_calls += 1
        if len(s) == 2 * n:
            return
        brute(s + "(")
        brute(s + ")")

    brute("")
    return {"code": PAREN_CODE, "n": n, "nodes": nodes, "steps": steps, "calls": len(nodes), "brute": brute_calls,
            "result": result}


# ---------------------------------------------------------------- 5. binary
BIN_CODE_ORIG = """def binary_search(array, target, left, right):
    middle_idx = (left + right) // 2

    middle = array[middle_idx]

    if target == middle:
        print("answer {}".format(middle_idx))
    elif middle > target:
        binary_search(array, target, left, middle_idx - 1)
    elif middle < target:
        binary_search(array, target, middle_idx + 1, right)
    else:
        return False"""

BIN_CODE_FIXED = """def binary_search(array, target, left, right):
    if left > right:              # 찾을 구간이 비었다
        return -1

    middle_idx = (left + right) // 2
    middle = array[middle_idx]

    if target == middle:
        return middle_idx
    elif middle > target:
        return binary_search(array, target, left, middle_idx - 1)
    else:
        return binary_search(array, target, middle_idx + 1, right)"""

BIN_ARRAY = sorted([30, 94, 92, 21, 37, 25, 47, 25, 53, 98, 19, 32, 32, 7])


def st_binary(array, target):
    # original: stop after the first repeated state, then report the real outcome
    orig = []
    seen = set()
    left, right = 0, len(array) - 1
    repeated = False
    while True:
        mid = (left + right) // 2
        v = array[mid]
        same = (left, right) in seen
        seen.add((left, right))
        entry = {"left": left, "right": right, "mid": mid, "v": v, "same": same, "ask": None}
        if orig:
            prev = orig[-1]
            wrong = [(f"left {prev['left']}, right {prev['right']}", "구간은 middle을 기준으로 바뀝니다. 그대로 두면 같은 칸만 다시 봅니다."),
                     (f"left {prev['mid']}, right {prev['right']}" if prev["v"] < target else f"left {prev['left']}, right {prev['mid']}",
                      "middle은 이미 확인했습니다. ±1을 해서 middle을 구간에서 뺍니다."),
                     (f"left {prev['left']}, right {prev['mid'] - 1}" if prev["v"] < target else f"left {prev['mid'] + 1}, right {prev['right']}",
                      f"array[middle]이 {prev['v']}이고 target이 {target}입니다. 큰지 작은지 다시 비교해 보세요.")]
            entry["ask"] = {"q": f"array[{prev['mid']}] = {prev['v']}, target = {target}. 다음 호출의 구간은?",
                            "o": options(f"b{len(orig)}", f"left {left}, right {right}", wrong)}
        orig.append(entry)
        if v == target:
            break
        if same:
            repeated = True
            break
        if v > target:
            right = mid - 1
        else:
            left = mid + 1

    src = cell("2026-09-22.ipynb", "88596a571140d60d").split("target = 25")[0].replace("print(middle_idx)", "pass")
    ns = {}
    exec(src, ns)
    _, log, err = record_calls("binary_search", ["left", "right"],
                               lambda: ns["binary_search"](list(array), target, 0, len(array) - 1))
    for i, e in enumerate(orig):
        assert log[i] == (e["left"], e["right"]), (i, log[i], e)
    if repeated:
        assert err is not None and "RecursionError" in err, err

    # fixed: same search with a real base case
    fixed = []

    def go(l, r):
        if l > r:
            fixed.append({"left": l, "right": r, "mid": None, "v": None, "empty": True})
            return -1
        m = (l + r) // 2
        v = array[m]
        fixed.append({"left": l, "right": r, "mid": m, "v": v, "empty": False})
        if v == target:
            return m
        if v > target:
            return go(l, m - 1)
        return go(m + 1, r)

    res = go(0, len(array) - 1)
    return {"array": array, "target": target, "orig": orig, "error": err, "calls": len(log), "repeated": repeated,
            "fixed": fixed, "fixedResult": res}


# ---------------------------------------------------------------- 6. dp
DP_CODE = """from collections import Counter

def solution(numbers, target):
    ways = Counter({0: 1})        # total별 경우의 수
    for n in numbers:
        next_ways = Counter()
        for total, count in ways.items():
            next_ways[total + n] += count
            next_ways[total - n] += count
        ways = next_ways
    return ways[target]"""


def st_dp(numbers, target):
    layers = [{0: 1}]
    steps = [{"k": "init", "line": 4, "msg": "아직 숫자를 하나도 안 썼습니다. total 0에 1가지가 있습니다.",
              "layers": [[[0, 1]]], "layer": 0, "from": None, "to": None, "ask": None}]

    def dump():
        return [[[t, c] for t, c in sorted(x.items())] for x in layers]

    ways = Counter({0: 1})
    for li, n in enumerate(numbers):
        nxt = Counter()
        layers.append({})
        for total, count in sorted(ways.items(), reverse=True):
            for line, t in ((8, total + n), (9, total - n)):
                had = nxt[t]
                nxt[t] += count
                ask = None
                if had:
                    ask = {"q": f"total {t} 칸에 이미 {had}가지가 있습니다. total {total}에서 {count}가지가 더 옵니다. 이 칸의 값은?",
                           "o": options(f"d{li}{t}", str(had + count), [
                               (str(max(had, count)), "둘 중 큰 값을 고르는 문제가 아닙니다. 경로 수는 더합니다."),
                               (str(had * count + (1 if had * count == had + count else 0)), "곱하지 않습니다. 이 칸으로 오는 길은 두 갈래의 합입니다."),
                               (str(had), "새로 도착한 길도 세야 합니다."),
                           ])}
                layers[-1] = {k: v for k, v in sorted(nxt.items())}
                msg = (f"total {total}의 {count}가지가 total {j_ro(t)} 갑니다."
                       + (f" 먼저 있던 {had}가지와 합쳐 {j(had + count, '이', '가')} 됩니다." if had else ""))
                steps.append({"k": "add", "line": line, "msg": msg, "layers": dump(), "layer": li + 1,
                              "from": [li, total], "to": [li + 1, t], "ask": ask})
        ways = nxt
    steps.append({"k": "end", "line": 11, "msg": f"ways[{target}] = {ways[target]}. 나무를 전부 돈 답과 같습니다.",
                  "layers": dump(), "layer": len(numbers), "from": None, "to": None, "ask": None})
    return {"code": DP_CODE, "steps": steps, "result": ways[target]}


def scale_numbers():
    """Calls vs states for numbers=[1]*20, target=2, measured."""
    numbers, target = [1] * 20, 2
    calls = 0
    states = set()
    answer = 0

    def dfs(i, t):
        nonlocal calls, answer
        calls += 1
        states.add((i, t))
        if i == len(numbers):
            answer += t == target
            return
        dfs(i + 1, t + numbers[i])
        dfs(i + 1, t - numbers[i])

    t0 = time.perf_counter()
    dfs(0, 0)
    t1 = time.perf_counter()
    ways = Counter({0: 1})
    for n in numbers:
        nxt = Counter()
        for total, count in ways.items():
            nxt[total + n] += count
            nxt[total - n] += count
        ways = nxt
    t2 = time.perf_counter()
    assert ways[target] == answer
    return {"calls": calls, "states": len(states), "answer": answer, "dfsSec": round(t1 - t0, 3),
            "dpSec": round(t2 - t1, 5)}


# ---------------------------------------------------------------- build
if __name__ == "__main__":
    data = {
        "target": st_target([1, 1, 1], 1),
        "pop": {
            "code": POP_CODE,
            "grid": POP_GRID,
            "popleft": st_pop(POP_GRID, "popleft"),
            "pop": st_pop(POP_GRID, "pop"),
        },
        "island": st_island(ISLAND_GRID),
        "paren": st_paren(3),
        "binary": {"code": BIN_CODE_ORIG, "fixedCode": BIN_CODE_FIXED, **st_binary(BIN_ARRAY, 26)},
        "dp": st_dp([1, 1, 1], 1),
        "scale": scale_numbers(),
        "python": sys.version.split()[0],
    }
    # the page's claim: popleft gives true shortest distances, pop does not
    truth = true_shortest(POP_GRID)
    bfs = {(r, c): d for r, c, d in data["pop"]["popleft"]["final"]}
    assert bfs == truth
    stk = {(r, c): d for r, c, d in data["pop"]["pop"]["final"]}
    diff = sorted(k for k in truth if stk[k] != truth[k])
    data["pop"]["diff"] = [list(k) for k in diff]
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print("python", data["python"])
    print("target  calls", data["target"]["calls"], "distinct", data["target"]["distinct"], "result",
          data["target"]["result"], "steps", len(data["target"]["steps"]),
          "asks", sum(1 for s in data["target"]["steps"] if s["ask"]))
    print("pop     goal popleft", data["pop"]["popleft"]["goal"], "pop", data["pop"]["pop"]["goal"], "diff cells", len(diff),
          "steps", len(data["pop"]["popleft"]["steps"]), len(data["pop"]["pop"]["steps"]))
    print("island  result", data["island"]["result"], "steps", len(data["island"]["steps"]),
          "asks", sum(1 for s in data["island"]["steps"] if s["ask"]))
    print("paren   calls", data["paren"]["calls"], "brute", data["paren"]["brute"], "result", data["paren"]["result"])
    print("binary  orig", [(e["left"], e["right"], e["mid"], e["same"]) for e in data["binary"]["orig"]])
    print("binary  error", data["binary"]["error"], "calls", data["binary"]["calls"])
    print("binary  fixed", [(e["left"], e["right"], e["mid"]) for e in data["binary"]["fixed"]], data["binary"]["fixedResult"])
    print("dp      result", data["dp"]["result"], "steps", len(data["dp"]["steps"]),
          "layers", data["dp"]["steps"][-1]["layers"])
    print("scale  ", data["scale"])
    print("bytes  ", OUT.stat().st_size)
